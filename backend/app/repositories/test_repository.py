
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.test import Test


class TestRepository:
    """
    Репозиторий для работы с сущностью Test.
    Содержит только чистые операции SQLAlchemy с сессией БД.
    Не содержит HTTPException и бизнес-правил.
    """

    def __init__(self, db: Session) -> None:
        self.db = db

    def get(self, test_id: int) -> Test | None:
        """Получить тест по первичному ключу ID."""
        return self.db.get(Test, test_id)

    def list(
        self,
        owner_id: int | None = None,
        is_published: bool | None = None,
    ) -> list[Test]:
        """Получить список тестов с опциональной фильтрацией."""
        stmt = select(Test)
        if owner_id is not None:
            stmt = stmt.where(Test.owner_id == owner_id)
        if is_published is not None:
            stmt = stmt.where(Test.is_published == is_published)
        return list(self.db.scalars(stmt).all())

    def create(self, test: Test) -> Test:
        """Добавить новый тест в БД, зафиксировать транзакцию и обновить объект."""
        self.db.add(test)
        self.db.commit()
        self.db.refresh(test)
        return test

    def save(self, test: Test) -> Test:
        """Сохранить изменения существующего теста и обновить объект."""
        self.db.commit()
        self.db.refresh(test)
        return test

    def delete(self, test: Test) -> None:
        """Удалить тест из базы данных и зафиксировать транзакцию."""
        self.db.delete(test)
        self.db.commit()
