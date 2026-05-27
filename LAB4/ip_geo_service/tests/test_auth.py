from __future__ import annotations

import pytest
from httpx import AsyncClient

from tests.conftest import auth_headers, login_user, register_user

pytestmark = pytest.mark.asyncio


async def test_user_registration(client: AsyncClient) -> None:
    data = await register_user(client)

    assert data["username"] == "ivan"
    assert data["email"] == "ivan@example.com"
    assert "id" in data
    assert "created_at" in data
    assert "password_hash" not in data


async def test_duplicate_registration_by_username_or_email(client: AsyncClient) -> None:
    await register_user(client)

    same_username = await client.post(
        "/api/auth/register",
        json={
            "username": "ivan",
            "email": "other@example.com",
            "password": "strong-password",
        },
    )
    assert same_username.status_code == 409
    assert "вже існує" in same_username.json()["detail"]

    same_email = await client.post(
        "/api/auth/register",
        json={
            "username": "petro",
            "email": "ivan@example.com",
            "password": "strong-password",
        },
    )
    assert same_email.status_code == 409
    assert "вже існує" in same_email.json()["detail"]


async def test_user_login(client: AsyncClient) -> None:
    await register_user(client)

    response = await client.post(
        "/api/auth/login",
        json={"username_or_email": "ivan", "password": "strong-password"},
    )

    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    assert response.json()["access_token"]


async def test_login_with_wrong_password(client: AsyncClient) -> None:
    await register_user(client)

    response = await client.post(
        "/api/auth/login",
        json={"username_or_email": "ivan", "password": "wrong-password"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Неправильний логін або пароль."


async def test_get_current_user_me(client: AsyncClient) -> None:
    await register_user(client)
    token = await login_user(client)

    response = await client.get("/api/auth/me", headers=auth_headers(token))

    assert response.status_code == 200
    assert response.json()["username"] == "ivan"
    assert response.json()["email"] == "ivan@example.com"
