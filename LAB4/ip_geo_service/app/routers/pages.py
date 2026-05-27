from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import APIRouter, Depends, Form, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from pydantic import ValidationError

from app.core.config import get_settings
from app.core.exceptions import ApplicationException
from app.db.mongodb import get_database
from app.dependencies.auth import get_optional_current_user_from_cookie
from app.models.user import User
from app.repositories.geo_request_repository import GeoRequestRepository
from app.repositories.user_repository import UserRepository
from app.schemas.auth import LoginRequest
from app.schemas.user import UserCreate
from app.services.auth_service import AuthService
from app.services.geo_service import GeoService

BASE_DIR = Path(__file__).resolve().parents[1]
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

router = APIRouter(tags=["Веб-сторінки"])


def render_template(
    request: Request,
    template_name: str,
    context: dict[str, Any] | None = None,
    status_code: int = status.HTTP_200_OK,
) -> HTMLResponse:
    template_context = {
        "request": request,
        "app_title": "Сервіс геолокації IP",
        **(context or {}),
    }
    return templates.TemplateResponse(request=request, name=template_name, context=template_context, status_code=status_code)


def redirect_to_login() -> RedirectResponse:
    return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)


def set_auth_cookie(response: RedirectResponse, token: str) -> None:
    max_age = get_settings().access_token_expire_minutes * 60
    response.set_cookie(
        key="access_token",
        value=token,
        max_age=max_age,
        httponly=True,
        samesite="lax",
    )


async def get_page_user(request: Request, database: Any) -> User | None:
    return await get_optional_current_user_from_cookie(request, database)


@router.get("/", response_class=HTMLResponse, summary="Головна сторінка")
async def index(request: Request, database: Any = Depends(get_database)) -> HTMLResponse:
    user = await get_page_user(request, database)
    return render_template(request, "index.html", {"user": user, "page_title": "Головна"})


@router.get("/register", response_class=HTMLResponse, summary="Сторінка реєстрації")
async def register_page(request: Request, database: Any = Depends(get_database)) -> HTMLResponse:
    user = await get_page_user(request, database)
    return render_template(request, "register.html", {"user": user, "page_title": "Реєстрація"})


@router.post(
    "/register",
    response_class=HTMLResponse,
    response_model=None,
    summary="Обробка форми реєстрації",
)
async def register_form(
    request: Request,
    username: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    database: Any = Depends(get_database),
) -> HTMLResponse | RedirectResponse:
    try:
        auth_service = AuthService(UserRepository(database))
        user = await auth_service.register(
            UserCreate(username=username, email=email, password=password)
        )
        token = auth_service.create_token_for_user(user)
        response = RedirectResponse(url="/dashboard", status_code=status.HTTP_303_SEE_OTHER)
        set_auth_cookie(response, token)
        return response
    except ValidationError:
        return render_template(
            request,
            "register.html",
            {
                "user": None,
                "page_title": "Реєстрація",
                "error": "Перевірте правильність імені, email та пароля.",
            },
            status.HTTP_422_UNPROCESSABLE_ENTITY,
        )
    except ApplicationException as exc:
        return render_template(
            request,
            "register.html",
            {"user": None, "page_title": "Реєстрація", "error": exc.detail},
            exc.status_code,
        )


@router.get("/login", response_class=HTMLResponse, summary="Сторінка входу")
async def login_page(request: Request, database: Any = Depends(get_database)) -> HTMLResponse:
    user = await get_page_user(request, database)
    return render_template(request, "login.html", {"user": user, "page_title": "Вхід"})


@router.post(
    "/login",
    response_class=HTMLResponse,
    response_model=None,
    summary="Обробка форми входу",
)
async def login_form(
    request: Request,
    username_or_email: str = Form(...),
    password: str = Form(...),
    database: Any = Depends(get_database),
) -> HTMLResponse | RedirectResponse:
    try:
        auth_service = AuthService(UserRepository(database))
        user = await auth_service.authenticate(
            LoginRequest(username_or_email=username_or_email, password=password)
        )
        token = auth_service.create_token_for_user(user)
        response = RedirectResponse(url="/dashboard", status_code=status.HTTP_303_SEE_OTHER)
        set_auth_cookie(response, token)
        return response
    except ValidationError:
        return render_template(
            request,
            "login.html",
            {
                "user": None,
                "page_title": "Вхід",
                "error": "Перевірте правильність введених даних.",
            },
            status.HTTP_422_UNPROCESSABLE_ENTITY,
        )
    except ApplicationException as exc:
        return render_template(
            request,
            "login.html",
            {"user": None, "page_title": "Вхід", "error": exc.detail},
            exc.status_code,
        )


@router.get("/logout", summary="Вихід користувача")
async def logout() -> RedirectResponse:
    response = RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)
    response.delete_cookie("access_token")
    return response


@router.get(
    "/dashboard",
    response_class=HTMLResponse,
    response_model=None,
    summary="Кабінет користувача",
)
async def dashboard(request: Request, database: Any = Depends(get_database)) -> HTMLResponse | RedirectResponse:
    user = await get_page_user(request, database)
    if user is None:
        return redirect_to_login()

    return render_template(
        request,
        "dashboard.html",
        {"user": user, "page_title": "Панель перевірки IP"},
    )


@router.post(
    "/dashboard",
    response_class=HTMLResponse,
    response_model=None,
    summary="Перевірка IP через веб-форму",
)
async def dashboard_lookup(
    request: Request,
    ip_address: str = Form(...),
    database: Any = Depends(get_database),
) -> HTMLResponse | RedirectResponse:
    user = await get_page_user(request, database)
    if user is None:
        return redirect_to_login()

    try:
        geo_result = await GeoService(GeoRequestRepository(database)).lookup_ip(ip_address, user)
        return render_template(
            request,
            "dashboard.html",
            {
                "user": user,
                "page_title": "Панель перевірки IP",
                "result": geo_result,
                "ip_address": ip_address,
            },
        )
    except ApplicationException as exc:
        return render_template(
            request,
            "dashboard.html",
            {
                "user": user,
                "page_title": "Панель перевірки IP",
                "error": exc.detail,
                "ip_address": ip_address,
            },
            exc.status_code,
        )


@router.get(
    "/history",
    response_class=HTMLResponse,
    response_model=None,
    summary="Сторінка історії запитів",
)
async def history_page(request: Request, database: Any = Depends(get_database)) -> HTMLResponse | RedirectResponse:
    user = await get_page_user(request, database)
    if user is None:
        return redirect_to_login()

    try:
        history = await GeoRequestRepository(database).list_by_user_id(user.id, limit=100)
        return render_template(
            request,
            "history.html",
            {"user": user, "page_title": "Історія запитів", "history": history},
        )
    except ApplicationException as exc:
        return render_template(
            request,
            "history.html",
            {
                "user": user,
                "page_title": "Історія запитів",
                "history": [],
                "error": exc.detail,
            },
            exc.status_code,
        )
