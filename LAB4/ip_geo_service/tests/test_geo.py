from __future__ import annotations

import pytest
from httpx import AsyncClient

from tests.conftest import auth_headers, login_user, register_user

pytestmark = pytest.mark.asyncio


async def test_lookup_geo_for_valid_ip(client: AsyncClient) -> None:
    await register_user(client)
    token = await login_user(client)

    response = await client.post(
        "/api/geo/lookup",
        json={"ip_address": "8.8.8.8"},
        headers=auth_headers(token),
    )

    data = response.json()
    assert response.status_code == 200
    assert data["ip_address"] == "8.8.8.8"
    assert data["country"] == "США"
    assert data["region"] == "Каліфорнія"
    assert data["city"] == "Маунтін-В'ю"
    assert data["latitude"] == 37.386
    assert data["longitude"] == -122.0838
    assert data["timezone"] == "America/Los_Angeles"
    assert data["isp"] == "Google LLC"


async def test_lookup_geo_for_invalid_ip(client: AsyncClient) -> None:
    await register_user(client)
    token = await login_user(client)

    response = await client.post(
        "/api/geo/lookup",
        json={"ip_address": "not-an-ip"},
        headers=auth_headers(token),
    )

    assert response.status_code == 400
    assert "IP-адреса некоректна" in response.json()["detail"]


async def test_lookup_geo_is_saved_to_history(client: AsyncClient) -> None:
    await register_user(client)
    token = await login_user(client)

    lookup_response = await client.post(
        "/api/geo/lookup",
        json={"ip_address": "8.8.4.4"},
        headers=auth_headers(token),
    )
    assert lookup_response.status_code == 200

    history_response = await client.get("/api/history", headers=auth_headers(token))
    history = history_response.json()

    assert history_response.status_code == 200
    assert len(history) == 1
    assert history[0]["ip_address"] == "8.8.4.4"
    assert history[0]["username"] == "ivan"


async def test_history_contains_only_current_user_requests(client: AsyncClient) -> None:
    await register_user(client, username="ivan", email="ivan@example.com")
    ivan_token = await login_user(client, username_or_email="ivan")
    await client.post(
        "/api/geo/lookup",
        json={"ip_address": "8.8.8.8"},
        headers=auth_headers(ivan_token),
    )

    await register_user(client, username="olena", email="olena@example.com")
    olena_token = await login_user(client, username_or_email="olena")
    await client.post(
        "/api/geo/lookup",
        json={"ip_address": "1.1.1.1"},
        headers=auth_headers(olena_token),
    )

    response = await client.get("/api/history", headers=auth_headers(ivan_token))
    history = response.json()

    assert response.status_code == 200
    assert len(history) == 1
    assert history[0]["ip_address"] == "8.8.8.8"
    assert history[0]["username"] == "ivan"
