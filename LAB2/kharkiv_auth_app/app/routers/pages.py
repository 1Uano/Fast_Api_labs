from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from app.core.config import settings
from app.services.auth_service import AuthenticationRequired, AuthService
from app.services.city_service import CityService


router = APIRouter()
templates = Jinja2Templates(directory=settings.templates_dir)
auth_service = AuthService()
city_service = CityService()


def _base_context(request: Request) -> dict:
    return {
        "request": request,
        "current_user": auth_service.get_current_user(request),
    }


@router.get("/", response_class=HTMLResponse)
async def index_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context=_base_context(request),
    )


@router.get("/city", response_class=HTMLResponse)
async def city_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="city.html",
        context={
            **_base_context(request),
            "city": city_service.get_city_info(),
        },
    )


@router.get("/profile", response_class=HTMLResponse)
async def profile_page(request: Request):
    try:
        current_user = auth_service.require_auth(request)
    except AuthenticationRequired:
        return RedirectResponse(url="/login", status_code=303)

    return templates.TemplateResponse(
        request=request,
        name="profile.html",
        context={
            "request": request,
            "current_user": current_user,
            "user": current_user,
        },
    )
