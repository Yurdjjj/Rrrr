from fastapi import APIRouter, Depends, status

from app.core.deps import get_user_service
from app.schemas.user import UserLogin, UserRead, UserRegister
from app.services.user_service import UserService

router = APIRouter(prefix="/api/auth", tags=["Auth"])


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register(
    data: UserRegister,
    service: UserService = Depends(get_user_service),
) -> UserRead:
    """Регистрация нового пользователя (хэширует пароль argon2id)."""
    return service.register(data)


@router.post("/login", response_model=UserRead, status_code=status.HTTP_200_OK)
def login(
    data: UserLogin,
    service: UserService = Depends(get_user_service),
) -> UserRead:
    """Проверка учетных данных пользователя (200 при успехе, 401 при неверных данных)."""
    return service.check_login(data)
