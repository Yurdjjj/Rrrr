"""Пользовательские исключения сервисного слоя.

Сервисный слой не знает про HTTP-коды и не использует HTTPException,
а выбрасывает доменные исключения, которые преобразуются в HTTP в main.py.
"""


class NotFoundError(Exception):
    """Объект не найден (соответствует 404 Not Found)."""


class ForbiddenError(Exception):
    """Действие запрещено (соответствует 403 Forbidden)."""


class ConflictError(Exception):
    """Конфликт данных, например дубликат email (соответствует 409 Conflict)."""


class AuthError(Exception):
    """Ошибка аутентификации (соответствует 401 Unauthorized)."""


class BadRequestError(Exception):
    """Нарушение бизнес-правила (соответствует 400 Bad Request)."""
