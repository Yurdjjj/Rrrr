from fastapi import APIRouter, Depends, Response, status

from app.core.deps import get_user_service, require_role
from app.models.user import User
from app.schemas.user import UserRead, UserUpdate
from app.services.user_service import UserService

router = APIRouter(prefix="/api/users", tags=["Users"])


@router.get("", response_model=list[UserRead], status_code=status.HTTP_200_OK)
def list_users(
    _: User = Depends(require_role("admin")),
    service: UserService = Depends(get_user_service),
) -> list[UserRead]:
    """Список всех пользователей (доступно только роли admin -> 200)."""
    return service.list_users()


@router.get("/{id}", response_model=UserRead, status_code=status.HTTP_200_OK)
def get_user(
    id: int,
    _: User = Depends(require_role("admin")),
    service: UserService = Depends(get_user_service),
) -> UserRead:
    """Получение пользователя по ID (доступно только роли admin -> 200)."""
    return service.get_user(id)


@router.patch("/{id}", response_model=UserRead, status_code=status.HTTP_200_OK)
def update_user(
    id: int,
    data: UserUpdate,
    current_user: User = Depends(require_role("admin")),
    service: UserService = Depends(get_user_service),
) -> UserRead:
    """Обновление имени или роли пользователя (роль admin, изменение своей роли -> 400)."""
    return service.update_user(user_id=id, data=data, current_user=current_user)


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    id: int,
    current_user: User = Depends(require_role("admin")),
    service: UserService = Depends(get_user_service),
) -> Response:
    """Удаление пользователя (роль admin, удаление самого себя -> 400, успех -> 204)."""
    service.delete_user(user_id=id, current_user=current_user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
