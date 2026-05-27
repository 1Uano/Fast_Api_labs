from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from pymongo import DESCENDING
from pymongo.errors import PyMongoError

from app.core.exceptions import DatabaseException
from app.models.geo_request import GeoRequest


class GeoRequestRepository:
    def __init__(self, database: Any) -> None:
        self.collection = database["geo_requests"]

    async def create(self, user_id: str, username: str, geo_data: dict[str, Any]) -> GeoRequest:
        document = {
            "user_id": user_id,
            "username": username,
            "ip_address": geo_data["ip_address"],
            "requested_at": geo_data.get("requested_at") or datetime.now(timezone.utc),
            "country": geo_data.get("country"),
            "region": geo_data.get("region"),
            "city": geo_data.get("city"),
            "latitude": geo_data.get("latitude"),
            "longitude": geo_data.get("longitude"),
            "timezone": geo_data.get("timezone"),
            "isp": geo_data.get("isp"),
            "organization": geo_data.get("organization"),
            "asn": geo_data.get("asn"),
            "country_code": geo_data.get("country_code"),
            "zip_code": geo_data.get("zip_code"),
            "raw_response": geo_data.get("raw_response", {}),
        }

        try:
            result = await self.collection.insert_one(document)
            document["_id"] = result.inserted_id
            return self._map_document(document)
        except PyMongoError as exc:
            raise DatabaseException() from exc

    async def list_by_user_id(self, user_id: str, limit: int = 50) -> list[GeoRequest]:
        try:
            cursor = (
                self.collection.find({"user_id": user_id})
                .sort("requested_at", DESCENDING)
                .limit(limit)
            )
            documents = await cursor.to_list(length=limit)
            return [self._map_document(document) for document in documents]
        except PyMongoError as exc:
            raise DatabaseException() from exc

    @staticmethod
    def _map_document(document: dict[str, Any]) -> GeoRequest:
        return GeoRequest(
            id=str(document["_id"]),
            user_id=document["user_id"],
            username=document["username"],
            ip_address=document["ip_address"],
            requested_at=document["requested_at"],
            country=document.get("country"),
            region=document.get("region"),
            city=document.get("city"),
            latitude=document.get("latitude"),
            longitude=document.get("longitude"),
            timezone=document.get("timezone"),
            isp=document.get("isp"),
            organization=document.get("organization"),
            asn=document.get("asn"),
            country_code=document.get("country_code"),
            zip_code=document.get("zip_code"),
            raw_response=document.get("raw_response", {}),
        )
