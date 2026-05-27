from pydantic import BaseModel, EmailStr, Field, field_validator


class FeedbackCreate(BaseModel):
    name: str = Field(min_length=2, max_length=60)
    email: EmailStr
    message: str = Field(min_length=10, max_length=1000)

    @field_validator("name", "email", "message", mode="before")
    @classmethod
    def strip_text_fields(cls, value: str) -> str:
        if isinstance(value, str):
            return value.strip()
        return value
