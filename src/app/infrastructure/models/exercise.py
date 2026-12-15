from uuid import UUID, uuid4

from sqlalchemy import String, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class ExerciseORM(Base):
    __tablename__ = "exercises"
    __table_args__ = (
        UniqueConstraint("name", "muscle_group", name="uq_exercise_name_muscle_group"),
    )
    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String(255), index=True)
    description: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    muscle_group: Mapped[str] = mapped_column(String(100), nullable=False)
