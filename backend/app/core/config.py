from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Конфигурация приложения.
    Все параметры читаются из .env.
    """

    app_name: str = "AI TestPlatform"
    PROJECT_NAME: str = "AI TestPlatform"
    ENVIRONMENT: str = "local"
    DEBUG: bool = True
    API_V1_STR: str = "/api"

    # Безопасность и авторизация Keycloak (10-сабақ)
    keycloak_issuer: str = Field(
        default="http://localhost:8081/auth/realms/quizai",
        alias="KEYCLOAK_ISSUER",
    )
    keycloak_jwks_url: str | None = Field(default=None, alias="KEYCLOAK_JWKS_URL")
    keycloak_audience: str = Field(default="quizai-api", alias="KEYCLOAK_AUDIENCE")
    keycloak_client_id: str = Field(default="quizai-web", alias="KEYCLOAK_CLIENT_ID")

    @property
    def jwks_url(self) -> str:
        """URL эндпоинта публичных JWKS ключей Keycloak."""
        return (
            self.keycloak_jwks_url
            or f"{self.keycloak_issuer}/protocol/openid-connect/certs"
        )

    # База данных
    DATABASE_URL: str = Field(
        default="postgresql+psycopg://quizai:change-me-local-only@localhost:5432/quizai",
        description="Строка подключения к PostgreSQL (из .env)",
    )

    @property
    def database_url(self) -> str:
        """Свойство для чтения и модификации строки подключения."""
        return self.DATABASE_URL

    @database_url.setter
    def database_url(self, value: str) -> None:
        self.DATABASE_URL = value

    # ИИ интеграция
    AI_API_KEY: str = Field(
        default="",
        description="API-ключ провайдера ИИ (из .env)",
    )

    # CORS
    CORS_ORIGINS: list[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
    ]

    model_config = SettingsConfigDict(
        env_file=("../.env", ".env"),
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


settings = Settings()
