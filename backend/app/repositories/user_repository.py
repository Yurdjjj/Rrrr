from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User


class UserRepository:
    """
    Репозиторий для работы с сущностью User.
    Содержит только чистые операции SQLAlchemy с сессией БД.
    Не содержит HTTPException и бизнес-правил.
    """

    def __init__(self, db: Session) -> None:
        self.db = db

    def get(self, user_id: int) -> User | None:
        """Получить пользователя по ID."""
        return self.db.get(User, user_id)

    def get_by_email(self, email: str) -> User | None:
        """Найти пользователя по email."""
        stmt = select(User).where(User.email == email)
        return self.db.scalar(stmt)

    def list(self) -> list[User]:
        """Получить список всех пользователей."""
        stmt = select(User).order_by(User.id)
        return list(self.db.scalars(stmt).all())

    def create(
        self,
        email: str,
        full_name: str,
        role: str,
        password_hash: str | None = None,
    ) -> User:
        """Создать нового пользователя, зафиксировать и обновить."""
        user = User(
            email=email,
            full_name=full_name,
            role=role,
            password_hash=password_hash,
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def save(self, user: User) -> User:
        """Сохранить изменения пользователя."""
        self.db.commit()
        self.db.refresh(user)
        return user

    def delete(self, user: User) -> None:
        """Удалить пользователя из БД."""
        self.db.delete(user)
        self.db.commit()
