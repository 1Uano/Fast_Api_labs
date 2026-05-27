from __future__ import annotations

from copy import deepcopy
from typing import Any

import pytest_asyncio
from bson import ObjectId
from httpx import ASGITransport, AsyncClient
from pymongo.errors import DuplicateKeyError

from app.db.mongodb import get_database
from app.main import app
from app.services.geo_service import GeoService


class InsertOneResult:
    def __init__(self, inserted_id: ObjectId) -> None:
        self.inserted_id = inserted_id


class InMemoryCursor:
    def __init__(self, documents: list[dict[str, Any]]) -> None:
        self.documents = documents

    def sort(self, field: str, direction: int) -> "InMemoryCursor":
        reverse = direction < 0
        self.documents.sort(key=lambda document: document.get(field), reverse=reverse)
        return self

    def limit(self, value: int) -> "InMemoryCursor":
        self.documents = self.documents[:value]
        return self

    async def to_list(self, length: int | None = None) -> list[dict[str, Any]]:
        if length is None:
            return deepcopy(self.documents)
        return deepcopy(self.documents[:length])


class InMemoryCollection:
    def __init__(self, name: str) -> None:
        self.name = name
        self.documents: list[dict[str, Any]] = []

    async def create_index(self, *args: Any, **kwargs: Any) -> None:
        return None

    async def insert_one(self, document: dict[str, Any]) -> InsertOneResult:
        stored_document = deepcopy(document)
        stored_document.setdefault("_id", ObjectId())

        if self.name == "users":
            for existing in self.documents:
                same_username = existing.get("username") == stored_document.get("username")
                same_email = existing.get("email") == stored_document.get("email")
                if same_username or same_email:
                    raise DuplicateKeyError("duplicate user")

        self.documents.append(stored_document)
        return InsertOneResult(stored_document["_id"])

    async def find_one(self, query: dict[str, Any]) -> dict[str, Any] | None:
        for document in self.documents:
            if self._matches(document, query):
                return deepcopy(document)
        return None

    def find(self, query: dict[str, Any]) -> InMemoryCursor:
        documents = [deepcopy(document) for document in self.documents if self._matches(document, query)]
        return InMemoryCursor(documents)

    def _matches(self, document: dict[str, Any], query: dict[str, Any]) -> bool:
        for key, value in query.items():
            if key == "$or":
                return any(self._matches(document, item) for item in value)
            if document.get(key) != value:
                return False
        return True


class InMemoryDatabase:
    def __init__(self) -> None:
        self.collections = {
            "users": InMemoryCollection("users"),
            "geo_requests": InMemoryCollection("geo_requests"),
        }

    def __getitem__(self, name: str) -> InMemoryCollection:
        if name not in self.collections:
            self.collections[name] = InMemoryCollection(name)
        return self.collections[name]


@pytest_asyncio.fixture
async def test_database() -> InMemoryDatabase:
    return InMemoryDatabase()


@pytest_asyncio.fixture
async def client(test_database: InMemoryDatabase, monkeypatch: Any) -> AsyncClient:
    async def fake_fetch_geo_data(self: GeoService, ip_address: str) -> dict[str, Any]:
        return {
            "status": "success",
            "query": ip_address,
            "country": "США",
            "countryCode": "US",
            "region": "CA",
            "regionName": "Каліфорнія",
            "city": "Маунтін-В'ю",
            "zip": "94043",
            "lat": 37.386,
            "lon": -122.0838,
            "timezone": "America/Los_Angeles",
            "isp": "Google LLC",
            "org": "Google Public DNS",
            "as": "AS15169 Google LLC",
        }

    app.dependency_overrides[get_database] = lambda: test_database
    monkeypatch.setattr(GeoService, "_fetch_geo_data", fake_fetch_geo_data)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as async_client:
        yield async_client

    app.dependency_overrides.clear()


def auth_headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


async def register_user(
    client: AsyncClient,
    username: str = "ivan",
    email: str = "ivan@example.com",
    password: str = "strong-password",
) -> dict[str, Any]:
    response = await client.post(
        "/api/auth/register",
        json={"username": username, "email": email, "password": password},
    )
    assert response.status_code == 201
    return response.json()


async def login_user(
    client: AsyncClient,
    username_or_email: str = "ivan",
    password: str = "strong-password",
) -> str:
    response = await client.post(
        "/api/auth/login",
        json={"username_or_email": username_or_email, "password": password},
    )
    assert response.status_code == 200
    token = response.json()["access_token"]
    assert token
    return token
