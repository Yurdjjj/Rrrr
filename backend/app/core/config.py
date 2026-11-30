from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Конфигурация приложения.
    Все чувствительные параметры и секреты читаются из .env.
    """

    app_name: str = "AI TestPlatform"
    PROJECT_NAME: str = "AI TestPlatform"
    ENVIRONMENT: str = "local"
    DEBUG: bool = True
    API_V1_STR: str = "/api"

    # Демо-пользователь по умолчанию (до подключения Keycloak на 10-м уроке)
    demo_user_email: str = "teacher@demo.kz"

    # Безопасность и авторизация (JWT)
    SECRET_KEY: str = Field(
        default="mock_secret_key_for_dev_and_tests_min_32_chars",
        description="Криптографический ключ для JWT токенов (из .env)",
    )
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    # База данных
    DATABASE_URL: str = Field(
        default="postgresql+psycopg://quizai:change-me-local-only@localhost:5432/quizai",
        description="Строка подключения к PostgreSQL (из .env)",
    )

    @property
    def database_url(self) -> str:
        """Свойство для чтения и модификации строки подключения (например, в тестах)."""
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
        case_sensitive=True,
        extra="ignore",
    )


settings = Settings()
