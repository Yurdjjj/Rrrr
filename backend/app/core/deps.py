import logging
from collections.abc import Callable

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2AuthorizationCodeBearer
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.security import (
    AuthUnavailableError,
    KeycloakVerifier,
    TokenVerifier,
    identity_from_claims,
)
from app.models.user import User
from app.repositories.test_repository import TestRepository
from app.repositories.user_repository import UserRepository
from app.services.test_service import TestService
from app.services.user_service import UserService

logger = logging.getLogger("quizai.auth")

oauth2_scheme = OAuth2AuthorizationCodeBearer(
    authorizationUrl=f"{settings.keycloak_issuer}/protocol/openid-connect/auth",
    tokenUrl=f"{settings.keycloak_issuer}/protocol/openid-connect/token",
    scopes={"openid": "OpenID Connect"},
    auto_error=True,
)


def get_token_verifier() -> TokenVerifier:
    """Фабрика верификатора токенов (может быть переопределена в тестах)."""
    return KeycloakVerifier(
        issuer=settings.keycloak_issuer,
        jwks_url=settings.jwks_url,
        audience=settings.keycloak_audience,
    )


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
    verifier: TokenVerifier = Depends(get_token_verifier),
) -> User:
    """
    Проверяет валидность Bearer-токена через Keycloak и синхронизирует пользователя в БД.
    Возвращает 401 при невалидном токене, 503 если Keycloak недоступен, 403 если нет роли.
    """
    try:
        claims = verifier.verify(token)
        identity = identity_from_claims(claims)
    except AuthUnavailableError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Keycloak қолжетімсіз",
        )
    except (jwt.PyJWTError, KeyError, ValueError) as exc:
        logger.warning("Токен қабылданбады: %s: %s", type(exc).__name__, exc)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Токен жоқ, қате немесе мерзімі өткен",
        )

    if identity.role is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Keycloak-та қосымша рөлі берілмеген",
        )

    return UserRepository(db).sync(identity, identity.role)


def require_role(*roles: str) -> Callable[[User], User]:
    """Фабрика проверки прав доступа по ролям из токена Keycloak."""

    def checker(user: User = Depends(get_current_user)) -> User:
        if user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Бұл әрекетке рұқсат жоқ",
            )
        return user

    return checker


def get_test_service(db: Session = Depends(get_db)) -> TestService:
    """Фабрика внедрения TestService."""
    repository = TestRepository(db=db)
    return TestService(repository=repository)


def get_user_service(db: Session = Depends(get_db)) -> UserService:
    """Фабрика внедрения UserService."""
    repository = UserRepository(db=db)
    return UserService(repository=repository)
