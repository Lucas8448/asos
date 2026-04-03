"""Assignment entity — asset-to-team-to-objective mapping."""

import uuid
from datetime import datetime, timezone

from sqlalchemy import String, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base


class Assignment(Base):
    __tablename__ = "assignments"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    asset_id: Mapped[str] = mapped_column(String(36), ForeignKey("assets.id"), nullable=False)
    team_id: Mapped[str] = mapped_column(String(36), ForeignKey("teams.id"), nullable=False)
    objective_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("objectives.id"), nullable=True)
    task_type: Mapped[str] = mapped_column(String(50), nullable=False, default="patrol")
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="pending")  # pending/active/completed
    assigned_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    asset = relationship("Asset", back_populates="assignments")
    team = relationship("Team", back_populates="assignments")
