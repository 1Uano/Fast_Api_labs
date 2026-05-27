from __future__ import annotations

from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    username_or_email: str = Field(..., min_length=3, examples=["ivan"])
    password: str = Field(..., min_length=6, max_length=72, examples=["strong-password"])


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
