from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from app.core.config import settings
from app.repositories.user_repository import UserRepository
from app.services.auth_service import AuthenticationRequired, AuthService, PermissionDenied


router = APIRouter()
templates = Jinja2Templates(directory=settings.templates_dir)
auth_service = AuthService()
user_repository = UserRepository()


@router.get("/admin", response_class=HTMLResponse)
async def admin_panel(request: Request):
    try:
        current_user = auth_service.require_admin(request)
    except AuthenticationRequired:
        return RedirectResponse(url="/login", status_code=303)
    except PermissionDenied as error:
        return templates.TemplateResponse(
            request=request,
            name="admin.html",
            context={
                "request": request,
                "current_user": auth_service.get_current_user(request),
                "access_denied": True,
                "error": str(error),
                "users": [],
            },
            status_code=403,
        )

    users = user_repository.list_users()
    return templates.TemplateResponse(
        request=request,
        name="admin.html",
        context={
            "request": request,
            "current_user": current_user,
            "access_denied": False,
            "users": users,
        },
    )
