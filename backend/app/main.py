import asyncio
import logging
import time
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Request, Response
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, StringConstraints

from . import config
from .auth import COOKIE, MAX_AGE, Auth
from .db import Database

logging.basicConfig(level=config.LOG_LEVEL, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("my-dashboard")

db = Database(config.DATA_DIR / "my-dashboard.db")
auth = Auth(db)
ADMIN = [Depends(auth.require)]  # add to every route that changes data
# What a locked-out browser may still ask for when PRIVATE is on: logging in, and the health check
PUBLIC_API = {"/api/auth", "/api/auth/login", "/api/auth/logout", "/api/health"}

app = FastAPI(title="My Dashboard", docs_url=None, redoc_url=None, openapi_url=None)


@app.middleware("http")
async def private_mode(request: Request, call_next):
    """With PRIVATE on, no data leaves without the password. Page files hold no data, so they still load."""
    path = request.url.path
    if path == "/api/summary" and auth.is_manager(request):
        return await call_next(request)
    if config.PRIVATE and path.startswith("/api/") and path not in PUBLIC_API and not auth.authenticated(request):
        return JSONResponse({"detail": "This dashboard is locked."}, 401)
    return await call_next(request)


# --- the example: replace it with your own ---------------------------------------------
class EntryIn(BaseModel):
    text: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]


@app.get("/api/entries")
def list_entries():
    return db.query("SELECT * FROM entries ORDER BY id DESC")


@app.get("/api/summary")
def manager_summary():
    """What dash-manager shows on its page. Each list can be empty."""
    entries = list_entries()
    return {
        "stats": [{"label": "Entries", "value": str(len(entries))}],
        # Things that need attention: level is "info" or "warning". Someone can dismiss one, and it stays away until
        # its id changes.
        "notices": [{"id": "empty", "level": "info", "text": "Nothing has been entered yet"}] if not entries else [],
        "recent": [{"at": e["created_at"], "text": e["text"]} for e in entries[:5]],
    }


@app.post("/api/entries", dependencies=ADMIN)
def add_entry(body: EntryIn):
    return db.query("INSERT INTO entries (text, created_at) VALUES (?, ?) RETURNING *",
                    (body.text, int(time.time())))[0]


@app.delete("/api/entries/{entry_id}", dependencies=ADMIN)
def remove_entry(entry_id: int):
    if not db.query("DELETE FROM entries WHERE id = ? RETURNING id", (entry_id,)):
        raise HTTPException(404, "That no longer exists")
    return {"ok": True}


# --- admin lock ------------------------------------------------------------------------
class PasswordIn(BaseModel):
    password: str


@app.get("/api/auth")
def auth_status(request: Request):
    return {"required": auth.required, "authenticated": auth.authenticated(request), "private": config.PRIVATE}


@app.post("/api/auth/login")
async def auth_login(body: PasswordIn, response: Response):
    if not auth.required:
        return {"required": False, "authenticated": True, "private": False}
    if not auth.check_password(body.password):
        await asyncio.sleep(1)  # slow down guessing
        raise HTTPException(401, "Wrong password")
    response.set_cookie(COOKIE, auth.make_token(), max_age=MAX_AGE, httponly=True, samesite="strict")
    return {"required": True, "authenticated": True, "private": config.PRIVATE}


@app.post("/api/auth/logout")
def auth_logout(response: Response):
    response.delete_cookie(COOKIE)
    return {"required": auth.required, "authenticated": not auth.required, "private": config.PRIVATE}


@app.get("/api/health")
def health():
    return {"ok": True}


# --- frontend --------------------------------------------------------------------------
if config.STATIC_DIR.is_dir():
    app.mount("/assets", StaticFiles(directory=config.STATIC_DIR / "assets"), name="assets")

    @app.get("/{path:path}", include_in_schema=False)
    async def spa(path: str):
        if path.startswith("api/"):
            raise HTTPException(404)
        root = config.STATIC_DIR.resolve()
        file = (root / path).resolve()
        if path and file.is_file() and root in file.parents:
            return FileResponse(file)
        return FileResponse(config.STATIC_DIR / "index.html")
else:
    log.info("No frontend build at %s; serving API only", config.STATIC_DIR)
