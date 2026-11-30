from app.core.passwords import hash_password, verify_password
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserLogin, UserRegister, UserUpdate
from app.services.errors import AuthError, BadRequestError, ConflictError, NotFoundError


class UserService:
    """
    Сервис бизнес-логики для пользователей и аутентификации.
    Не содержит HTTPException и SQL-запросов (работает через UserRepository).
    """

    def __init__(self, repository: UserRepository) -> None:
        self.repository = repository

    def register(self, data: UserRegister) -> User:
        """Регистрация нового пользователя с проверкой уникальности email и хешированием пароля."""
        if self.repository.get_by_email(data.email):
            raise ConflictError("Бұл email бұрын тіркелген")

        return self.repository.create(
            email=data.email,
            full_name=data.full_name,
            role=data.role,
            password_hash=hash_password(data.password),
        )

    def check_login(self, data: UserLogin) -> User:
        """Проверка логина и пароля пользователя."""
        user = self.repository.get_by_email(data.email)
        if user is None or not verify_password(data.password, user.password_hash):
            raise AuthError("Email немесе құпиясөз қате")
        return user

    def list_users(self) -> list[User]:
        """Получение списка всех пользователей (для администратора)."""
        return self.repository.list()

    def get_user(self, user_id: int) -> User:
        """Получение пользователя по ID или NotFoundError."""
        user = self.repository.get(user_id)
        if user is None:
            raise NotFoundError(f"Пайдаланушы табылмады: id={user_id}")
        return user

    def update_user(
        self,
        user_id: int,
        data: UserUpdate,
        current_user: User,
    ) -> User:
        """Обновление пользователя администратором."""
        user = self.get_user(user_id)
        changes = data.model_dump(exclude_unset=True, exclude_none=True)

        if user.id == current_user.id and "role" in changes and changes["role"] != current_user.role:
            raise BadRequestError("Өз рөліңізді өзгерте алмайсыз")

        for field, value in changes.items():
            setattr(user, field, value)

        return self.repository.save(user)

    def delete_user(self, user_id: int, current_user: User) -> None:
        """Удаление пользователя администратором."""
        user = self.get_user(user_id)
        if user.id == current_user.id:
            raise BadRequestError("Өзіңізді өшіре алмайсыз")
        self.repository.delete(user)
