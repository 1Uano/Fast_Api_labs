from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from pydantic import ValidationError

from app.core.config import settings
from app.schemas.user import UserCreate, UserLogin
from app.services.auth_service import AuthService, RegistrationError


router = APIRouter()
templates = Jinja2Templates(directory=settings.templates_dir)
auth_service = AuthService()


def _base_context(request: Request) -> dict:
    return {
        "request": request,
        "current_user": auth_service.get_current_user(request),
    }


@router.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="register.html",
        context={
            **_base_context(request),
            "form": {},
            "error": None,
        },
    )


@router.post("/register", response_class=HTMLResponse)
async def register_user(
    request: Request,
    username: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
):
    form_data = {
        "username": username.strip(),
        "email": email.strip(),
    }

    try:
        user_data = UserCreate(
            username=form_data["username"],
            email=form_data["email"],
            password=password,
        )
        auth_service.register_user(user_data)
    except ValidationError:
        return templates.TemplateResponse(
            request=request,
            name="register.html",
            context={
                **_base_context(request),
                "form": form_data,
                "error": "Перевірте поля: ім'я від 3 символів, коректний email, пароль від 6 символів.",
            },
            status_code=400,
        )
    except RegistrationError as error:
        return templates.TemplateResponse(
            request=request,
            name="register.html",
            context={
                **_base_context(request),
                "form": form_data,
                "error": str(error),
            },
            status_code=400,
        )

    return RedirectResponse(url="/login?registered=1", status_code=303)


@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request, registered: int | None = None):
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={
            **_base_context(request),
            "form": {},
            "error": None,
            "message": "Реєстрація успішна. Тепер увійдіть у свій профіль."
            if registered
            else None,
        },
    )


@router.post("/login", response_class=HTMLResponse)
async def login_user(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
):
    form_data = {"username": username.strip()}

    try:
        credentials = UserLogin(username=form_data["username"], password=password)
    except ValidationError:
        return templates.TemplateResponse(
            request=request,
            name="login.html",
            context={
                **_base_context(request),
                "form": form_data,
                "error": "Введіть ім'я користувача та пароль.",
                "message": None,
            },
            status_code=400,
        )

    user = auth_service.authenticate_user(credentials)
    if user is None:
        return templates.TemplateResponse(
            request=request,
            name="login.html",
            context={
                **_base_context(request),
                "form": form_data,
                "error": "Неправильне ім'я користувача або пароль.",
                "message": None,
            },
            status_code=401,
        )

    auth_service.login_user(request, user)
    return RedirectResponse(url="/profile", status_code=303)


@router.get("/logout")
async def logout_user(request: Request):
    auth_service.logout_user(request)
    return RedirectResponse(url="/", status_code=303)
