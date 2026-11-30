from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr

Role = Literal["student", "teacher", "admin"]


class UserRead(BaseModel):
    """Схема чтения профиля пользователя."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    keycloak_id: str
    email: EmailStr
    full_name: str
    role: Role
    created_at: datetime
