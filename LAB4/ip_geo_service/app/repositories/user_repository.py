from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from bson import ObjectId
from pymongo.errors import DuplicateKeyError, PyMongoError

from app.core.exceptions import DatabaseException, UserAlreadyExistsException
from app.models.user import User


class UserRepository:
    def __init__(self, database: Any) -> None:
        self.collection = database["users"]

    async def get_by_id(self, user_id: str) -> User | None:
        if not ObjectId.is_valid(user_id):
            return None

        try:
            document = await self.collection.find_one({"_id": ObjectId(user_id)})
            return self._map_document(document) if document else None
        except PyMongoError as exc:
            raise DatabaseException() from exc

    async def get_by_username(self, username: str) -> User | None:
        try:
            document = await self.collection.find_one({"username": username})
            return self._map_document(document) if document else None
        except PyMongoError as exc:
            raise DatabaseException() from exc

    async def get_by_email(self, email: str) -> User | None:
        try:
            document = await self.collection.find_one({"email": email})
            return self._map_document(document) if document else None
        except PyMongoError as exc:
            raise DatabaseException() from exc

    async def get_by_username_or_email(self, username_or_email: str) -> User | None:
        try:
            document = await self.collection.find_one(
                {"$or": [{"username": username_or_email}, {"email": username_or_email}]}
            )
            return self._map_document(document) if document else None
        except PyMongoError as exc:
            raise DatabaseException() from exc

    async def create(self, username: str, email: str, password_hash: str) -> User:
        document = {
            "username": username,
            "email": email,
            "password_hash": password_hash,
            "created_at": datetime.now(timezone.utc),
        }

        try:
            result = await self.collection.insert_one(document)
            document["_id"] = result.inserted_id
            return self._map_document(document)
        except DuplicateKeyError as exc:
            raise UserAlreadyExistsException() from exc
        except PyMongoError as exc:
            raise DatabaseException() from exc

    @staticmethod
    def _map_document(document: dict[str, Any]) -> User:
        return User(
            id=str(document["_id"]),
            username=document["username"],
            email=document["email"],
            password_hash=document["password_hash"],
            created_at=document["created_at"],
        )
