<h1><img src="frontend/public/favicon.svg" alt="" width="40" align="top"> My Dashboard</h1>

A starting point for a self-hosted dashboard that [dash-manager](https://github.com/sparkison/dash-manager) can install and update. It also runs by itself in Docker.

**Included:** FastAPI and SQLite, React with Tailwind and shadcn/ui, light and dark themes, an optional password (`ADMIN_PASSWORD`, and `PRIVATE` to lock viewing too), tests, and GitHub Actions that make releases.

## Start a new dashboard

1. On GitHub, choose **Use this template**, then clone your new repository.
2. Give it a name and a port from 7200 to 7399 that no other dashboard uses:

   ```sh
   scripts/rename.sh plant-tracker "Plant Tracker" 7240
   ```

3. Write a description in `dash-app.json` and draw an icon in `frontend/public/favicon.svg`.
4. Replace this README. The other dashboards, such as [Jarvis](https://github.com/sparkison/jarvis), use this order: what it does, Screenshots, Run it, In dash-manager, anything of its own, Development, License.
5. Replace the example, which is marked in `backend/app/db.py`, `backend/app/main.py` and `frontend/src/App.tsx`.

## Release it

Push a version tag. GitHub Actions tests it and adds the bundle dash-manager installs to a new release:

```sh
git tag v1.0.0 && git push origin v1.0.0
```

Then paste the repository's link in dash-manager. Later tags show up there as updates, and the footer shows the version.

To try it before releasing, build the frontend, run `scripts/bundle.sh`, and choose the file it makes under **Install from a file**.

## Run it by itself

```sh
docker compose up -d --build
```

Open `http://<your-server>:7230`. Everything is stored in `./data`; back that folder up.

| Variable | Default | |
|---|---|---|
| `PORT` | `7230` | Port to open it on, if another app has that one |
| `ADMIN_PASSWORD` | *(none)* | Password for making changes |
| `PRIVATE` | `false` | Ask for the password before showing anything |
| `TZ` | `America/Denver` | Time zone |

It's meant for a home network. Don't expose it to the internet without authentication in front, such as Cloudflare Access.

## Rules for running in dash-manager

- Keep everything that has to last in `DATA_DIR`. The rest is replaced with each update.
- Changes to the database's tables have to work on existing data. If a new version doesn't start, dash-manager puts the old one and its data back.
- Give every environment variable of your own an entry under `settings` in `dash-app.json`, and it becomes a field in dash-manager.
- Keep links and requests relative, such as `api/entries` and not `/api/entries`. dash-manager opens the app under a path, like `/plant-tracker/`.
- `/api/summary` is what dash-manager shows on its page: a few numbers, things that need attention, and what happened lately. Change it along with the example.
- Keep `/api/health` open without a password. It's how dash-manager knows the app is up.

## Development

```sh
cd backend && uv venv --seed --python 3.12 .venv && .venv/bin/pip install -r requirements-dev.txt
DATA_DIR=../data .venv/bin/uvicorn app.main:app --reload --port 7230   # API on :7230

cd frontend && npm install && npm run dev   # app on :5173, using that API
```

Without [uv](https://docs.astral.sh/uv/), use `python3.12 -m venv .venv` instead.

Checks: `ruff check` in the root, `pytest` in `backend`, and `npm run lint` and `npm run build` in `frontend`.

## License

[MIT](LICENSE) © 2026 [sparkison](https://github.com/sparkison)
