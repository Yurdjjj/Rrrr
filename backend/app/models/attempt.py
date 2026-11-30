from datetime import datetime
from typing import TYPE_CHECKING, Any

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Integer, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import JSON

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.test import Test
    from app.models.user import User


class Attempt(Base):
    """Модель попытки прохождения теста студентом."""

    __tablename__ = "attempts"
    __table_args__ = (
        CheckConstraint("score >= 0", name="check_attempt_score_non_negative"),
        CheckConstraint("total >= 0", name="check_attempt_total_non_negative"),
        CheckConstraint("score <= total", name="check_attempt_score_le_total"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    test_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("tests.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    student_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    answers: Mapped[Any] = mapped_column(JSON().with_variant(JSONB, "postgresql"), nullable=False)
    score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    total: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    # Отношения
    test: Mapped["Test"] = relationship("Test", back_populates="attempts")
    student: Mapped["User"] = relationship("User", back_populates="attempts")
