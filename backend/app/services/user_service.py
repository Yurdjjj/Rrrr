from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.services.errors import BadRequestError, NotFoundError


class UserService:
    """Сервис управления пользователями для администратора."""

    def __init__(self, repository: UserRepository) -> None:
        self.repository = repository

    def list_users(self) -> list[User]:
        """Получить список всех пользователей."""
        return self.repository.list()

    def get_user(self, user_id: int) -> User:
        """Получить пользователя по ID или выбросить NotFoundError."""
        user = self.repository.get(user_id)
        if user is None:
            raise NotFoundError(f"Пайдаланушы табылмады: id={user_id}")
        return user

    def delete_user(self, user_id: int, current_user: User) -> None:
        """Удалить пользователя (запрещено удалять самого себя)."""
        user = self.get_user(user_id)
        if user.id == current_user.id:
            raise BadRequestError("Өзіңізді өшіре алмайсыз")
        self.repository.delete(user)
