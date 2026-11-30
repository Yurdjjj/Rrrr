from pydantic import BaseModel, Field


class HealthRead(BaseModel):
    """Схема ответа для эндпоинта проверки работоспособности сервиса и БД."""

    status: str
    environment: str
    services: dict[str, str] = Field(default_factory=dict)
