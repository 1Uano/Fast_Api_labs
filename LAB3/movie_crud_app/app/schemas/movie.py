from pydantic import BaseModel, ConfigDict, Field, field_validator


class MovieBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=150)
    director: str = Field(..., min_length=1, max_length=120)
    genre: str = Field(..., min_length=1, max_length=80)
    duration: int = Field(..., gt=0, le=600)

    @field_validator("title", "director", "genre")
    @classmethod
    def strip_text_fields(cls, value: str) -> str:
        stripped_value = value.strip()
        if not stripped_value:
            raise ValueError("Поле не може бути порожнім.")
        return stripped_value


class MovieCreate(MovieBase):
    pass


class MovieUpdate(MovieBase):
    pass


class MovieRead(MovieBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
