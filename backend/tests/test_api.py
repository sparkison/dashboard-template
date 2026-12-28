import os
import tempfile

os.environ["DATA_DIR"] = tempfile.mkdtemp()
os.environ["ADMIN_PASSWORD"] = "letmein"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app import config, main  # noqa: E402


@pytest.fixture
def client():
    return TestClient(main.app)


def test_changes_need_the_password(client):
    assert client.get("/api/entries").json() == []
    assert client.post("/api/entries", json={"text": "hi"}).status_code == 401
    assert client.post("/api/auth/login", json={"password": "wrong"}).status_code == 401
    assert client.post("/api/auth/login", json={"password": "letmein"}).status_code == 200
    entry = client.post("/api/entries", json={"text": " hi "}).json()
    assert entry["text"] == "hi"
    assert client.delete(f"/api/entries/{entry['id']}").status_code == 200
    assert client.delete(f"/api/entries/{entry['id']}").status_code == 404


def test_private_hides_everything_but_the_health_check(client, monkeypatch):
    monkeypatch.setattr(config, "PRIVATE", True)
    assert client.get("/api/entries").status_code == 401
    assert client.get("/api/health").status_code == 200


def test_summary_for_dash_manager(client, monkeypatch):
    monkeypatch.setattr(config, "PRIVATE", True)
    monkeypatch.setattr(config, "SUMMARY_TOKEN", "token")
    assert client.get("/api/summary").status_code == 401
    assert client.get("/api/summary", headers={"Authorization": "Bearer wrong"}).status_code == 401
    manager = {"Authorization": "Bearer token"}
    assert client.get("/api/summary", headers=manager).json()["notices"][0]["id"] == "empty"
    assert client.get("/api/entries", headers=manager).status_code == 401  # good for the summary only
