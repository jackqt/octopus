# octopus

Personal hub that hosts all my API services. Python + FastAPI + SQLite, API only.

## Structure

```
src/octopus/
  main.py          app factory, registers all service routers
  config.py        data dir / db path (overridable via OCTOPUS_DATA_DIR, OCTOPUS_DB_PATH)
  db.py            sqlite connection helpers + schema init
  services/        one module per API service
    health.py      /health
    __init__.py    ROUTERS list — add new routers here
```

## Run

```sh
uv sync
uv run uvicorn octopus.main:app --reload
```

## Test

```sh
uv run pytest
```

## Add a new API service

1. Create `src/octopus/services/<name>.py` with an `APIRouter`.
2. Add its router to `ROUTERS` in `src/octopus/services/__init__.py`.
3. If it needs tables, add `CREATE TABLE IF NOT EXISTS ...` in `init_db()` in `db.py`.
