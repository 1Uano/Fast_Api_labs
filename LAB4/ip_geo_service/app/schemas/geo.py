from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class GeoLookupRequest(BaseModel):
    ip_address: str = Field(..., examples=["8.8.8.8"])


class GeoLookupResponse(BaseModel):
    id: str
    ip_address: str
    requested_at: datetime
    country: str | None = None
    region: str | None = None
    city: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    timezone: str | None = None
    isp: str | None = None
    organization: str | None = None
    asn: str | None = None
    country_code: str | None = None
    zip_code: str | None = None
    raw_response: dict[str, Any] = Field(default_factory=dict)


class GeoHistoryItem(GeoLookupResponse):
    user_id: str
    username: str
