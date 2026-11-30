from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import settings


class Base(DeclarativeBase):
    """Базовый декларативный класс для всех ORM-моделей SQLAlchemy 2."""
    pass


def get_sync_database_url(url: str) -> str:
    """
    Адаптирует схему подключения для синхронного psycopg драйвера,
    если в переменной окружения указан asyncpg или postgres://.
    """
    if url.startswith("postgresql+asyncpg://"):
        return url.replace("postgresql+asyncpg://", "postgresql+psycopg://", 1)
    if url.startswith("postgres://"):
        return url.replace("postgres://", "postgresql+psycopg://", 1)
    if url.startswith("postgresql://") and not url.startswith("postgresql+"):
        return url.replace("postgresql://", "postgresql+psycopg://", 1)
    return url


# Синхронный движок SQLAlchemy
engine = create_engine(
    get_sync_database_url(settings.database_url),
    echo=settings.DEBUG,
    pool_pre_ping=True,
)

# Фабрика сессий
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


def get_db() -> Generator[Session, None, None]:
    """
    Зависимость FastAPI (Dependency) для предоставления сессии базы данных
    с гарантированным закрытием после завершения запроса.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
