from contextlib import asynccontextmanager

from fastapi import FastAPI

from octopus.db import init_db
from octopus.services import ROUTERS


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


def create_app() -> FastAPI:
    app = FastAPI(title="octopus", lifespan=lifespan)
    for router in ROUTERS:
        app.include_router(router)
    return app


app = create_app()
