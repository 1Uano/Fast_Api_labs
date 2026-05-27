from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends

from app.core.exceptions import ApplicationException, raise_http_error
from app.db.mongodb import get_database
from app.dependencies.auth import get_current_user
from app.models.user import User
from app.repositories.geo_request_repository import GeoRequestRepository
from app.schemas.geo import GeoHistoryItem

router = APIRouter(prefix="/api/history", tags=["Історія запитів"])


@router.get(
    "",
    response_model=list[GeoHistoryItem],
    summary="Історія IP-запитів поточного користувача",
)
async def get_history(
    current_user: User = Depends(get_current_user),
    database: Any = Depends(get_database),
) -> list[GeoHistoryItem]:
    try:
        history = await GeoRequestRepository(database).list_by_user_id(current_user.id, limit=100)
        return [GeoHistoryItem(**item.model_dump()) for item in history]
    except ApplicationException as exc:
        raise_http_error(exc)
