from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import DateTime, ForeignKey, Index, String
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.infrastructure.models.workout_set import WorkoutSetORM


class WorkoutORM(Base):
    __tablename__ = "workouts"
    __table_args__ = (Index("ix_workouts_user_id_performed_at", "user_id", "performed_at"),)
    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    title: Mapped[str] = mapped_column(String(255))
    performed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    notes: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    sets: Mapped[list[WorkoutSetORM]] = relationship(
        lazy="selectin", order_by="WorkoutSetORM.position, WorkoutSetORM.id"
    )
