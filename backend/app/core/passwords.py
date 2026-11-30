"""Утилиты для безопасного хеширования паролей с использованием argon2."""
from pwdlib import PasswordHash

_hasher = PasswordHash.recommended()  # argon2


def hash_password(password: str) -> str:
    """Создает безопасный argon2id хеш пароля."""
    return _hasher.hash(password)


def verify_password(password: str, password_hash: str | None) -> bool:
    """
    Проверяет соответствие пароля хешу.
    Если у пользователя нет хеша (демо-пользователи из seed), возвращает False.
    """
    if not password_hash:
        return False
    return _hasher.verify(password, password_hash)
