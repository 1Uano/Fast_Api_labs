from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=32, examples=["ivan"])
    email: EmailStr = Field(..., examples=["ivan@example.com"])
    password: str = Field(..., min_length=6, max_length=72, examples=["strong-password"])


class UserPublic(BaseModel):
    id: str
    username: str
    email: EmailStr
    created_at: datetime
