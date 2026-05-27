from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from app.core.config import settings
from app.db.init_db import init_db
from app.routers import admin, auth, pages


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    init_db()
    yield


def create_app() -> FastAPI:
    application = FastAPI(title=settings.project_name, lifespan=lifespan)

    application.add_middleware(
        SessionMiddleware,
        secret_key=settings.session_secret_key,
        same_site="lax",
    )
    application.mount(
        "/static",
        StaticFiles(directory=settings.static_dir),
        name="static",
    )

    application.include_router(pages.router)
    application.include_router(auth.router)
    application.include_router(admin.router)

    return application


app = create_app()
