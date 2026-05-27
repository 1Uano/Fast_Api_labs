from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends

from app.core.exceptions import ApplicationException, raise_http_error
from app.db.mongodb import get_database
from app.dependencies.auth import get_current_user
from app.models.user import User
from app.repositories.geo_request_repository import GeoRequestRepository
from app.schemas.geo import GeoLookupRequest, GeoLookupResponse
from app.services.geo_service import GeoService

router = APIRouter(prefix="/api/geo", tags=["Геолокація"])


@router.post(
    "/lookup",
    response_model=GeoLookupResponse,
    summary="Отримання геолокації IP-адреси",
)
async def lookup_ip(
    lookup_data: GeoLookupRequest,
    current_user: User = Depends(get_current_user),
    database: Any = Depends(get_database),
) -> GeoLookupResponse:
    try:
        service = GeoService(GeoRequestRepository(database))
        return await service.lookup_ip(lookup_data.ip_address, current_user)
    except ApplicationException as exc:
        raise_http_error(exc)
