from __future__ import annotations

from typing import Any

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.exceptions import ApplicationException
from app.core.security import decode_access_token
from app.db.mongodb import get_database
from app.models.user import User
from app.repositories.user_repository import UserRepository

bearer_scheme = HTTPBearer(auto_error=False)


def _auth_error(detail: str = "Потрібна авторизація користувача.") -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
        headers={"WWW-Authenticate": "Bearer"},
    )


async def _resolve_user_from_token(token: str, database: Any) -> User:
    try:
        payload = decode_access_token(token)
        user_id = payload.get("sub")
        if not isinstance(user_id, str):
            raise _auth_error("JWT-токен не містить ідентифікатор користувача.")

        user = await UserRepository(database).get_by_id(user_id)
        if user is None:
            raise _auth_error("Користувача для цього JWT-токена не знайдено.")
        return user
    except ApplicationException as exc:
        raise _auth_error(exc.detail) from exc


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    database: Any = Depends(get_database),
) -> User:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise _auth_error()

    return await _resolve_user_from_token(credentials.credentials, database)


async def get_optional_current_user_from_cookie(request: Request, database: Any) -> User | None:
    token = request.cookies.get("access_token")
    if not token:
        return None

    try:
        return await _resolve_user_from_token(token, database)
    except HTTPException:
        return None
