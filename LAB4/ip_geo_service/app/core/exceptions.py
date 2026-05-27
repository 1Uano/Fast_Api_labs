from __future__ import annotations

from typing import NoReturn

from fastapi import HTTPException, status


class ApplicationException(Exception):
    def __init__(self, status_code: int, detail: str) -> None:
        self.status_code = status_code
        self.detail = detail
        super().__init__(detail)

    def to_http_exception(self) -> HTTPException:
        return HTTPException(status_code=self.status_code, detail=self.detail)


class UserAlreadyExistsException(ApplicationException):
    def __init__(self) -> None:
        super().__init__(
            status.HTTP_409_CONFLICT,
            "Користувач з таким ім'ям або email вже існує.",
        )


class InvalidCredentialsException(ApplicationException):
    def __init__(self) -> None:
        super().__init__(
            status.HTTP_401_UNAUTHORIZED,
            "Неправильний логін або пароль.",
        )


class UnauthorizedException(ApplicationException):
    def __init__(self, detail: str = "Потрібна авторизація користувача.") -> None:
        super().__init__(status.HTTP_401_UNAUTHORIZED, detail)


class InvalidIPAddressException(ApplicationException):
    def __init__(self) -> None:
        super().__init__(
            status.HTTP_400_BAD_REQUEST,
            "IP-адреса некоректна. Введіть правильну IPv4 або IPv6 адресу.",
        )


class GeoLocationNotFoundException(ApplicationException):
    def __init__(self) -> None:
        super().__init__(
            status.HTTP_404_NOT_FOUND,
            "Геолокаційні дані для цієї IP-адреси не знайдено.",
        )


class GeoProviderException(ApplicationException):
    def __init__(self) -> None:
        super().__init__(
            status.HTTP_502_BAD_GATEWAY,
            "Зовнішній сервіс геолокації тимчасово недоступний.",
        )


class DatabaseException(ApplicationException):
    def __init__(self) -> None:
        super().__init__(
            status.HTTP_500_INTERNAL_SERVER_ERROR,
            "Помилка бази даних. Спробуйте повторити запит пізніше.",
        )


def raise_http_error(exception: ApplicationException) -> NoReturn:
    raise exception.to_http_exception()
