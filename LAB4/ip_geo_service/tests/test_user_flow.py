from __future__ import annotations

import pytest
from httpx import AsyncClient

from tests.conftest import auth_headers

pytestmark = pytest.mark.asyncio


async def test_full_user_flow(client: AsyncClient) -> None:
    register_response = await client.post(
        "/api/auth/register",
        json={
            "username": "maria",
            "email": "maria@example.com",
            "password": "strong-password",
        },
    )
    assert register_response.status_code == 201
    assert register_response.json()["username"] == "maria"

    login_response = await client.post(
        "/api/auth/login",
        json={"username_or_email": "maria", "password": "strong-password"},
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    me_response = await client.get("/api/auth/me", headers=auth_headers(token))
    assert me_response.status_code == 200
    assert me_response.json()["email"] == "maria@example.com"

    lookup_response = await client.post(
        "/api/geo/lookup",
        json={"ip_address": "8.8.8.8"},
        headers=auth_headers(token),
    )
    lookup_data = lookup_response.json()
    assert lookup_response.status_code == 200
    assert lookup_data["country"] == "США"
    assert lookup_data["city"] == "Маунтін-В'ю"

    history_response = await client.get("/api/history", headers=auth_headers(token))
    history = history_response.json()
    assert history_response.status_code == 200
    assert len(history) == 1
    assert history[0]["ip_address"] == "8.8.8.8"
    assert history[0]["country"] == "США"
