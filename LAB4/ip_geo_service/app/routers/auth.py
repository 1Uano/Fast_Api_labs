from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, status

from app.core.exceptions import ApplicationException, raise_http_error
from app.db.mongodb import get_database
from app.dependencies.auth import get_current_user
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import LoginRequest, TokenResponse
from app.schemas.user import UserCreate, UserPublic
from app.services.auth_service import AuthService

router = APIRouter(prefix="/api/auth", tags=["Авторизація"])


@router.post(
    "/register",
    response_model=UserPublic,
    status_code=status.HTTP_201_CREATED,
    summary="Реєстрація користувача",
)
async def register_user(
    user_data: UserCreate,
    database: Any = Depends(get_database),
) -> User:
    try:
        return await AuthService(UserRepository(database)).register(user_data)
    except ApplicationException as exc:
        raise_http_error(exc)


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Вхід користувача та отримання JWT",
)
async def login_user(
    login_data: LoginRequest,
    database: Any = Depends(get_database),
) -> TokenResponse:
    try:
        auth_service = AuthService(UserRepository(database))
        user = await auth_service.authenticate(login_data)
        token = auth_service.create_token_for_user(user)
        return TokenResponse(access_token=token)
    except ApplicationException as exc:
        raise_http_error(exc)


@router.get(
    "/me",
    response_model=UserPublic,
    summary="Дані поточного користувача",
)
async def get_me(current_user: User = Depends(get_current_user)) -> User:
    return current_user
