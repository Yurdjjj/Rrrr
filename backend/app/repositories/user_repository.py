from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import Identity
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

    def get_by_keycloak_id(self, keycloak_id: str) -> User | None:
        """Найти пользователя по постоянному идентификатору Keycloak (sub)."""
        stmt = select(User).where(User.keycloak_id == keycloak_id)
        return self.db.scalar(stmt)

    def list(self) -> list[User]:
        """Получить список всех пользователей."""
        stmt = select(User).order_by(User.id)
        return list(self.db.scalars(stmt).all())

    def sync(self, identity: Identity, role: str) -> User:
        """
        Синхронизирует данные пользователя из токена Keycloak с локальной таблицей users.
        При первом входе связывает legacy-аккаунты по email или создает новую запись.
        """
        user = self.get_by_keycloak_id(identity.keycloak_id)

        if user is None:
            legacy = self.get_by_email(identity.email)
            if legacy and legacy.keycloak_id.startswith("legacy-"):
                user = legacy
                user.keycloak_id = identity.keycloak_id

        if user is None:
            user = User(
                keycloak_id=identity.keycloak_id,
                email=identity.email,
                full_name=identity.full_name,
                role=role,
            )
            self.db.add(user)
        elif (user.email, user.full_name, user.role) == (
            identity.email,
            identity.full_name,
            role,
        ) and not self.db.is_modified(user):
            return user
        else:
            user.email, user.full_name, user.role = (
                identity.email,
                identity.full_name,
                role,
            )

        self.db.commit()
        self.db.refresh(user)
        return user

    def delete(self, user: User) -> None:
        """Удалить пользователя из БД."""
        self.db.delete(user)
        self.db.commit()
