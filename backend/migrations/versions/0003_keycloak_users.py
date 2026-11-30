"""keycloak users

Revision ID: 0003
Revises: 0002
Create Date: 2026-11-30 18:00:00.000000

"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0003"
down_revision: str | None = "0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # 1. Сначала добавляем колонку keycloak_id как nullable
    op.add_column("users", sa.Column("keycloak_id", sa.String(length=64), nullable=True))

    # 2. Заполняем существующие записи временным legacy ID
    op.execute("UPDATE users SET keycloak_id = 'legacy-' || id WHERE keycloak_id IS NULL")

    # 3. Делаем колонку NOT NULL и уникальным индексом
    op.alter_column("users", "keycloak_id", nullable=False)
    op.create_index(op.f("ix_users_keycloak_id"), "users", ["keycloak_id"], unique=True)

    # 4. Удаляем старую колонку password_hash (управление паролями полностью в Keycloak)
    op.drop_column("users", "password_hash")


def downgrade() -> None:
    op.add_column("users", sa.Column("password_hash", sa.String(length=255), nullable=True))
    op.drop_index(op.f("ix_users_keycloak_id"), table_name="users")
    op.drop_column("users", "keycloak_id")
