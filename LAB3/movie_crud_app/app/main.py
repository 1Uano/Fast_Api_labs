from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.core.config import settings
from app.db.init_db import init_db
from app.routers import movies


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    init_db()
    yield


app = FastAPI(
    title=settings.project_name,
    description=settings.project_description,
    lifespan=lifespan,
)

app.mount(
    "/static",
    StaticFiles(directory=settings.static_dir),
    name="static",
)

app.include_router(movies.router)
