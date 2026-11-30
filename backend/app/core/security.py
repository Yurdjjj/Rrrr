import logging
from dataclasses import dataclass
from typing import Any, Protocol

import jwt

logger = logging.getLogger("quizai.auth")

APP_ROLES = ("admin", "teacher", "student")


class AuthUnavailableError(Exception):
    """Выбрасывается, когда сервер Keycloak (JWKS) недоступен."""


@dataclass
class Identity:
    """Данные идентичности пользователя, извлеченные из проверенного токена."""

    keycloak_id: str
    email: str
    full_name: str
    role: str | None


class TokenVerifier(Protocol):
    """Протокол верификатора токенов для внедрения зависимостей и изоляции в тестах."""

    def verify(self, token: str) -> dict[str, Any]:
        ...


class KeycloakVerifier:
    """Верификатор токенов Keycloak по публичным ключам JWKS (алгоритм RS256)."""

    def __init__(self, issuer: str, jwks_url: str, audience: str) -> None:
        self.issuer = issuer
        self.jwks_url = jwks_url
        self.audience = audience
        self._jwks = jwt.PyJWKClient(jwks_url, cache_keys=True)

    def verify(self, token: str) -> dict[str, Any]:
        try:
            signing_key = self._jwks.get_signing_key_from_jwt(token)
        except Exception as exc:
            logger.warning("Не удалось получить публичный ключ JWKS: %s: %s", type(exc).__name__, exc)
            raise AuthUnavailableError("Keycloak қолжетімсіз") from exc

        return jwt.decode(
            token,
            signing_key.key,
            algorithms=["RS256"],
            issuer=self.issuer,
            audience=self.audience,
            options={
                "require": ["exp", "iat", "iss", "sub", "aud"],
                "verify_signature": True,
            },
        )


def identity_from_claims(claims: dict[str, Any]) -> Identity:
    """Извлекает сущность Identity из проверенного JWT-пейлоада."""
    roles = set(claims.get("realm_access", {}).get("roles", []))
    role = next((r for r in APP_ROLES if r in roles), None)

    return Identity(
        keycloak_id=claims["sub"],
        email=claims.get("email", ""),
        full_name=claims.get("name") or claims.get("preferred_username") or claims.get("email", ""),
        role=role,
    )
