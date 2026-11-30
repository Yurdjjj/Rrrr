from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field

Role = Literal["student", "teacher", "admin"]
RegisterRole = Literal["student", "teacher"]


class UserRegister(BaseModel):
    """Схема регистрации нового пользователя."""

    email: EmailStr
    full_name: str = Field(min_length=2, max_length=120)
    password: str = Field(min_length=8, max_length=128)
    role: RegisterRole = "student"


class UserLogin(BaseModel):
    """Схема входа (проверка email и пароля)."""

    email: EmailStr
    password: str


class UserUpdate(BaseModel):
    """Схема обновления пользователя администратором."""

    full_name: str | None = Field(default=None, min_length=2, max_length=120)
    role: Role | None = None


class UserRead(BaseModel):
    """Схема чтения публичного профиля пользователя (без хеша пароля!)."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    full_name: str
    role: Role
    created_at: datetime
