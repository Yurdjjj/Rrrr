from app.models.test import Test
from app.models.user import User
from app.repositories.test_repository import TestRepository
from app.schemas.test import TestCreate, TestUpdate
from app.services.errors import ForbiddenError, NotFoundError


class TestService:
    """
    Служба бизнес-логики для тестов.
    Проверяет бизнес-правила и права доступа, не содержит прямого SQL и HTTPException.
    """

    def __init__(self, repository: TestRepository) -> None:
        self.repository = repository

    def list_tests(
        self,
        owner_id: int | None = None,
        is_published: bool | None = None,
    ) -> list[Test]:
        """Получить список тестов."""
        return self.repository.list(owner_id=owner_id, is_published=is_published)

    def get_test_or_404(self, test_id: int) -> Test:
        """Получить тест или вызвать ошибку NotFoundError."""
        test = self.repository.get(test_id=test_id)
        if not test:
            raise NotFoundError(f"Тест табылмады: id={test_id}")
        return test

    def create_test(self, test_in: TestCreate, current_user: User) -> Test:
        """Создать новый тест с привязкой к текущему пользователю."""
        new_test = Test(
            title=test_in.title,
            topic=test_in.topic,
            owner_id=current_user.id,
            is_published=False,
        )
        return self.repository.create(new_test)

    def update_test(
        self,
        test_id: int,
        test_in: TestUpdate,
        current_user: User,
    ) -> Test:
        """Обновить тест (только автор или администратор)."""
        test = self.get_test_or_404(test_id=test_id)
        if test.owner_id != current_user.id and current_user.role != "admin":
            raise ForbiddenError("Бұл тест сіздікі емес")

        changes = test_in.model_dump(exclude_unset=True, exclude_none=True)
        for field, value in changes.items():
            setattr(test, field, value)

        return self.repository.save(test)

    def delete_test(self, test_id: int, current_user: User) -> None:
        """Удалить тест (только автор или администратор)."""
        test = self.get_test_or_404(test_id=test_id)
        if test.owner_id != current_user.id and current_user.role != "admin":
            raise ForbiddenError("Бұл тест сіздікі емес")
        self.repository.delete(test)
