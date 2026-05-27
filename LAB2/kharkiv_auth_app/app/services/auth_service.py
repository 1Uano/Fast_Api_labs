from fastapi import Request

from app.core.security import hash_password, verify_password
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreate, UserLogin, UserPublic


class RegistrationError(ValueError):
    pass


class AuthenticationRequired(PermissionError):
    pass


class PermissionDenied(PermissionError):
    pass


class AuthService:
    def __init__(self, user_repository: UserRepository | None = None) -> None:
        self.user_repository = user_repository or UserRepository()

    def register_user(self, user_data: UserCreate) -> UserPublic:
        if self.user_repository.get_by_username(user_data.username):
            raise RegistrationError("Користувач із таким ім'ям уже існує.")

        if self.user_repository.get_by_email(str(user_data.email)):
            raise RegistrationError("Користувач із таким email уже існує.")

        password_hash = hash_password(user_data.password)
        return self.user_repository.create_user(
            user=user_data,
            password_hash=password_hash,
            role="user",
        )

    def authenticate_user(self, credentials: UserLogin) -> UserPublic | None:
        user = self.user_repository.get_by_username(credentials.username)

        if user is None:
            return None

        if not verify_password(credentials.password, user.password_hash):
            return None

        return UserPublic(
            id=user.id,
            username=user.username,
            email=user.email,
            role=user.role,
        )

    def login_user(self, request: Request, user: UserPublic) -> None:
        request.session["user_id"] = user.id

    def logout_user(self, request: Request) -> None:
        request.session.clear()

    def get_current_user(self, request: Request) -> UserPublic | None:
        user_id = request.session.get("user_id")
        if not isinstance(user_id, int):
            return None

        user = self.user_repository.get_by_id(user_id)
        if user is None:
            request.session.pop("user_id", None)

        return user

    def require_auth(self, request: Request) -> UserPublic:
        user = self.get_current_user(request)
        if user is None:
            raise AuthenticationRequired("Потрібно увійти в систему.")
        return user

    def require_admin(self, request: Request) -> UserPublic:
        user = self.require_auth(request)
        if user.role != "admin":
            raise PermissionDenied("У вас немає доступу до адмін-панелі.")
        return user
