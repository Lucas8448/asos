"""ReplayFrame entity — per-tick state snapshot for deterministic replay."""

import uuid
from datetime import datetime, timezone

from sqlalchemy import String, Integer, Text, DateTime, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base


class ReplayFrame(Base):
    __tablename__ = "replay_frames"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    mission_id: Mapped[str] = mapped_column(String(36), ForeignKey("missions.id"), nullable=False)
    tick: Mapped[int] = mapped_column(Integer, nullable=False)
    state_snapshot_json: Mapped[str] = mapped_column(Text, nullable=False, default="{}")
    timestamp: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))

    __table_args__ = (Index("ix_replay_frames_mission_tick", "mission_id", "tick"),)

    mission = relationship("Mission", back_populates="replay_frames")
