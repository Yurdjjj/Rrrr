from collections.abc import Callable

from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.models.user import User
from app.repositories.test_repository import TestRepository
from app.repositories.user_repository import UserRepository
from app.services.test_service import TestService
from app.services.user_service import UserService


def get_current_user(
    db: Session = Depends(get_db),
    x_user_email: str | None = Header(None, alias="X-User-Email"),
) -> User:
    """
    Получает текущего пользователя из БД по email.
    Использует settings.demo_user_email по умолчанию или заголовок X-User-Email.
    Если пользователь отсутствует в БД -> 401 Unauthorized с подсказкой.
    """
    email_to_check = x_user_email or settings.demo_user_email
    user = UserRepository(db).get_by_email(email_to_check)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Демо-пайдаланушы жоқ ({email_to_check}): python -m app.seed іске қосыңыз",
        )
    return user


def require_role(*roles: str) -> Callable[[User], User]:
    """
    Фабрика проверки прав доступа по роли.
    Если роль пользователя не входит в roles -> 403 Forbidden.
    """

    def checker(user: User = Depends(get_current_user)) -> User:
        if user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Недостаточно прав для выполнения действия",
            )
        return user

    return checker


def get_test_service(db: Session = Depends(get_db)) -> TestService:
    """Фабрика для внедрения TestService с инициализированным репозиторием."""
    repository = TestRepository(db=db)
    return TestService(repository=repository)


def get_user_service(db: Session = Depends(get_db)) -> UserService:
    """Фабрика для внедрения UserService с инициализированным репозиторием."""
    repository = UserRepository(db=db)
    return UserService(repository=repository)
