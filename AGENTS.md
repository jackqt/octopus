# AGENTS.md

## Project
octopus is a personal, API-only hub hosting all of the owner's API services.
Personal use only, low traffic, low memory footprint. Do not add frontend/UI.

## Stack
- Python >= 3.12, FastAPI, Uvicorn
- SQLite (stdlib `sqlite3`, WAL mode), stored in `data/octopus.db`
- Dependency/venv management: `uv`
- Tests: `pytest` + `httpx` (`fastapi.testclient`)

## Layout
```
src/octopus/
  main.py           create_app() factory, lifespan runs init_db(), includes ROUTERS
  config.py         DATA_DIR / DB_PATH, overridable via OCTOPUS_DATA_DIR / OCTOPUS_DB_PATH
  db.py             connect(), get_db() context manager, init_db() schema
  services/
    __init__.py     ROUTERS list — register new service routers here
    health.py       GET /health
tests/              one test module per service
data/               sqlite db (gitignored)
```

## Commands
```sh
uv sync                              # install deps
uv run uvicorn octopus.main:app --reload
uv run pytest                        # run tests
```

## Conventions
- One module per API service in `src/octopus/services/<name>.py`, exporting an `APIRouter`.
- Register every new router in `ROUTERS` in `src/octopus/services/__init__.py`.
- Add tables with `CREATE TABLE IF NOT EXISTS` inside `init_db()` in `db.py`.
- Access SQLite only through `get_db()` (handles commit/rollback/close); keep connections short-lived and queries simple — optimize for low memory, not scale.
- API responses are JSON; keep endpoints stateless and lightweight.
- Tests: use `TestClient(create_app())` inside `with` block so lifespan/`init_db()` runs. Set `OCTOPUS_DB_PATH` to a temp file in tests to avoid touching `data/`.
- No comments unless necessary; follow existing minimal style.
- Do not add heavy dependencies or infrastructure (no ORM, no Redis, no Docker) unless explicitly requested.
