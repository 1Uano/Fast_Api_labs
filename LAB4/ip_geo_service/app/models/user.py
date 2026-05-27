from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, EmailStr


class User(BaseModel):
    id: str
    username: str
    email: EmailStr
    password_hash: str
    created_at: datetime
