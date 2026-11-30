from fastapi import APIRouter, Depends, Response, status

from app.core.deps import get_current_user, get_test_service, require_role
from app.models.user import User
from app.schemas.test import TestCreate, TestRead, TestUpdate
from app.services.test_service import TestService

router = APIRouter(prefix="/api/tests", tags=["Tests"])


@router.get("", response_model=list[TestRead], status_code=status.HTTP_200_OK)
def list_tests(
    is_published: bool | None = None,
    service: TestService = Depends(get_test_service),
    current_user: User = Depends(get_current_user),
) -> list[TestRead]:
    """1. GET список тестов (status 200, требует авторизации)."""
    return service.list_tests(is_published=is_published)


@router.post("", response_model=TestRead, status_code=status.HTTP_201_CREATED)
def create_test(
    test_in: TestCreate,
    current_user: User = Depends(require_role("teacher", "admin")),
    service: TestService = Depends(get_test_service),
) -> TestRead:
    """2. POST создание теста (status 201, только преподаватель или администратор)."""
    return service.create_test(test_in=test_in, current_user=current_user)


@router.get("/{id}", response_model=TestRead, status_code=status.HTTP_200_OK)
def get_test(
    id: int,
    service: TestService = Depends(get_test_service),
    current_user: User = Depends(get_current_user),
) -> TestRead:
    """3. GET получение теста по id (status 200, требует авторизации)."""
    return service.get_test_or_404(test_id=id)


@router.patch("/{id}", response_model=TestRead, status_code=status.HTTP_200_OK)
def update_test(
    id: int,
    test_in: TestUpdate,
    current_user: User = Depends(get_current_user),
    service: TestService = Depends(get_test_service),
) -> TestRead:
    """4. PATCH обновление теста (status 200, автор или администратор)."""
    return service.update_test(test_id=id, test_in=test_in, current_user=current_user)


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_test(
    id: int,
    current_user: User = Depends(get_current_user),
    service: TestService = Depends(get_test_service),
) -> Response:
    """5. DELETE удаление теста (status 204, автор или администратор)."""
    service.delete_test(test_id=id, current_user=current_user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
