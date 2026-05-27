from datetime import date

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.core.config import settings
from app.routers import feedback, pages


def create_app() -> FastAPI:
    app = FastAPI(title=settings.app_name, version=settings.app_version)

    templates = Jinja2Templates(directory=settings.templates_dir)
    templates.env.globals.update(
        app_name=settings.app_name,
        current_year=date.today().year,
    )

    app.state.templates = templates
    app.mount(
        settings.static_url,
        StaticFiles(directory=settings.static_dir),
        name="static",
    )

    app.include_router(pages.router)
    app.include_router(feedback.router)

    return app


app = create_app()
