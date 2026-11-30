from fastapi import APIRouter, Depends, Response, status

from app.core.deps import get_user_service, require_role
from app.models.user import User
from app.schemas.user import UserRead
from app.services.user_service import UserService

router = APIRouter(prefix="/api/users", tags=["Users"])


@router.get("", response_model=list[UserRead], status_code=status.HTTP_200_OK)
def list_users(
    _: User = Depends(require_role("admin")),
    service: UserService = Depends(get_user_service),
) -> list[UserRead]:
    """Список всех пользователей (доступно только администратору)."""
    return service.list_users()


@router.get("/{id}", response_model=UserRead, status_code=status.HTTP_200_OK)
def get_user(
    id: int,
    _: User = Depends(require_role("admin")),
    service: UserService = Depends(get_user_service),
) -> UserRead:
    """Получение пользователя по ID (доступно только администратору)."""
    return service.get_user(id)


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    id: int,
    current_user: User = Depends(require_role("admin")),
    service: UserService = Depends(get_user_service),
) -> Response:
    """Удаление пользователя (доступно только администратору, удаление себя -> 400)."""
    service.delete_user(user_id=id, current_user=current_user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
