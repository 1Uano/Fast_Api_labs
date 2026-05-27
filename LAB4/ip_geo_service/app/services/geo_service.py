from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

import httpx

from app.core.config import Settings, get_settings
from app.core.exceptions import GeoLocationNotFoundException, GeoProviderException
from app.models.user import User
from app.repositories.geo_request_repository import GeoRequestRepository
from app.schemas.geo import GeoLookupResponse
from app.services.ip_validation_service import IPValidationService


class GeoService:
    def __init__(
        self,
        geo_request_repository: GeoRequestRepository,
        settings: Settings | None = None,
    ) -> None:
        self.geo_request_repository = geo_request_repository
        self.settings = settings or get_settings()

    async def lookup_ip(self, ip_address: str, user: User) -> GeoLookupResponse:
        normalized_ip = IPValidationService.normalize(ip_address)
        provider_data = await self._fetch_geo_data(normalized_ip)
        geo_data = self._build_geo_data(normalized_ip, provider_data)
        saved_request = await self.geo_request_repository.create(user.id, user.username, geo_data)
        return GeoLookupResponse(**saved_request.model_dump())

    async def _fetch_geo_data(self, ip_address: str) -> dict[str, Any]:
        url = f"{self.settings.geo_api_base_url.rstrip('/')}/{ip_address}"
        params = {
            "fields": (
                "status,message,country,countryCode,region,regionName,city,zip,"
                "lat,lon,timezone,isp,org,as,query"
            )
        }

        try:
            async with httpx.AsyncClient(timeout=self.settings.geo_api_timeout_seconds) as client:
                response = await client.get(url, params=params)
        except httpx.RequestError as exc:
            raise GeoProviderException() from exc

        if response.status_code == 404:
            raise GeoLocationNotFoundException()
        if response.status_code >= 400:
            raise GeoProviderException()

        try:
            data = response.json()
        except ValueError as exc:
            raise GeoProviderException() from exc

        if data.get("status") == "fail":
            raise GeoLocationNotFoundException()

        return data

    @staticmethod
    def _build_geo_data(ip_address: str, provider_data: dict[str, Any]) -> dict[str, Any]:
        if not provider_data:
            raise GeoLocationNotFoundException()

        return {
            "ip_address": ip_address,
            "requested_at": datetime.now(timezone.utc),
            "country": provider_data.get("country"),
            "region": provider_data.get("regionName") or provider_data.get("region"),
            "city": provider_data.get("city"),
            "latitude": provider_data.get("lat"),
            "longitude": provider_data.get("lon"),
            "timezone": provider_data.get("timezone"),
            "isp": provider_data.get("isp"),
            "organization": provider_data.get("org"),
            "asn": provider_data.get("as"),
            "country_code": provider_data.get("countryCode"),
            "zip_code": provider_data.get("zip"),
            "raw_response": provider_data,
        }
