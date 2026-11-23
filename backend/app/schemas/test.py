from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class TestCreate(BaseModel):
    """Схема создания теста (поля, отправляемые клиентом)."""

    title: str = Field(
        ...,
        min_length=3,
        max_length=200,
        description="Название теста (от 3 до 200 символов)",
        examples=["Основы Python"],
    )
    topic: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Тема или предметная область теста",
        examples=["Программирование"],
    )


class TestUpdate(BaseModel):
    """Схема частичного обновления теста (все поля опциональны)."""

    title: str | None = Field(
        default=None,
        min_length=3,
        max_length=200,
        description="Новое название теста",
    )
    topic: str | None = Field(
        default=None,
        min_length=1,
        max_length=255,
        description="Новая тема теста",
    )


class TestRead(BaseModel):
    """Схема ответа с данными теста."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    topic: str
    owner_id: int
    is_published: bool
    created_at: datetime
