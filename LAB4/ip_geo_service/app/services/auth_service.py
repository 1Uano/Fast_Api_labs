from __future__ import annotations

from app.core.exceptions import InvalidCredentialsException, UserAlreadyExistsException
from app.core.security import create_access_token, get_password_hash, verify_password
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import LoginRequest
from app.schemas.user import UserCreate


class AuthService:
    def __init__(self, user_repository: UserRepository) -> None:
        self.user_repository = user_repository

    async def register(self, user_data: UserCreate) -> User:
        username = user_data.username.strip().lower()
        email = user_data.email.lower()

        user_by_username = await self.user_repository.get_by_username(username)
        user_by_email = await self.user_repository.get_by_email(email)
        if user_by_username or user_by_email:
            raise UserAlreadyExistsException()

        password_hash = get_password_hash(user_data.password)
        return await self.user_repository.create(username, email, password_hash)

    async def authenticate(self, login_data: LoginRequest) -> User:
        username_or_email = login_data.username_or_email.strip().lower()
        user = await self.user_repository.get_by_username_or_email(username_or_email)

        if user is None or not verify_password(login_data.password, user.password_hash):
            raise InvalidCredentialsException()

        return user

    @staticmethod
    def create_token_for_user(user: User) -> str:
        return create_access_token({"sub": user.id, "username": user.username})
