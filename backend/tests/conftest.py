import time
from typing import Any
from uuid import uuid4

import jwt
import pytest
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi.testclient import TestClient

from app.core.config import settings
from app.core.database import Base, engine
from app.core.deps import get_token_verifier
from app.main import app

# Переключение на тестовую базу данных
if not settings.database_url.endswith("_test"):
    settings.database_url += "_test"

# Генерация RSA ключевой пары для автономного тестирования токенов без поднятого Keycloak
_private_key = rsa.generate_private_key(
    public_exponent=65537,
    key_size=2048,
    backend=default_backend(),
)
_public_key = _private_key.public_key()

_pem_private = _private_key.private_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PrivateFormat.PKCS8,
    encryption_algorithm=serialization.NoEncryption(),
)
_pem_public = _public_key.public_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PublicFormat.SubjectPublicKeyInfo,
)

# Другой независимый ключ для теста с "чужой подписью"
_wrong_private_key = rsa.generate_private_key(
    public_exponent=65537,
    key_size=2048,
    backend=default_backend(),
)
_pem_wrong_private = _wrong_private_key.private_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PrivateFormat.PKCS8,
    encryption_algorithm=serialization.NoEncryption(),
)


class MockTokenVerifier:
    """Мок-верификатор, проверяющий токены по открытому тестовому RSA-ключу."""

    def __init__(self, public_key: bytes, issuer: str, audience: str) -> None:
        self.public_key = public_key
        self.issuer = issuer
        self.audience = audience

    def verify(self, token: str) -> dict[str, Any]:
        return jwt.decode(
            token,
            self.public_key,
            algorithms=["RS256"],
            issuer=self.issuer,
            audience=self.audience,
            options={
                "require": ["exp", "iat", "iss", "sub", "aud"],
                "verify_signature": True,
            },
        )


def make_token(
    sub: str | None = None,
    email: str = "test@example.com",
    roles: list[str] | None = None,
    name: str = "Test User",
    iat: int | None = None,
    exp: int | None = None,
    iss: str | None = None,
    aud: str | None = None,
    use_wrong_key: bool = False,
) -> str:
    """Создает валидный RS256 JWT токен для тестов."""
    now = int(time.time())
    payload = {
        "sub": sub or str(uuid4()),
        "email": email,
        "name": name,
        "iss": iss or settings.keycloak_issuer,
        "aud": aud or settings.keycloak_audience,
        "iat": iat if iat is not None else now,
        "exp": exp if exp is not None else now + 300,
        "realm_access": {"roles": roles if roles is not None else ["student"]},
    }
    key_to_use = _pem_wrong_private if use_wrong_key else _pem_private
    return jwt.encode(payload, key_to_use, algorithm="RS256")


def bearer(token: str) -> dict[str, str]:
    """Возвращает заголовок авторизации."""
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture(autouse=True)
def clean_state():
    """Изоляция каждого теста: сброс таблиц БД и подмена верификатора на мок."""
    try:
        Base.metadata.drop_all(engine)
        Base.metadata.create_all(engine)
    except Exception:
        pass

    mock_verifier = MockTokenVerifier(
        public_key=_pem_public,
        issuer=settings.keycloak_issuer,
        audience=settings.keycloak_audience,
    )
    app.dependency_overrides[get_token_verifier] = lambda: mock_verifier
    yield
    app.dependency_overrides.pop(get_token_verifier, None)


@pytest.fixture
def client():
    return TestClient(app)
