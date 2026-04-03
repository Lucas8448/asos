"""Mission entity — top-level unit of work."""

import uuid
from datetime import datetime, timezone

from sqlalchemy import String, Integer, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base


class Mission(Base):
    __tablename__ = "missions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="draft")  # draft/active/completed/failed
    seed: Mapped[int] = mapped_column(Integer, nullable=False, default=42)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc)
    )

    # Relationships
    objectives = relationship("Objective", back_populates="mission", cascade="all, delete-orphan")
    constraints = relationship("Constraint", back_populates="mission", cascade="all, delete-orphan")
    phases = relationship("Phase", back_populates="mission", cascade="all, delete-orphan")
    teams = relationship("Team", back_populates="mission", cascade="all, delete-orphan")
    contacts = relationship("Contact", back_populates="mission", cascade="all, delete-orphan")
    threat_zones = relationship("ThreatZone", back_populates="mission", cascade="all, delete-orphan")
    events = relationship("Event", back_populates="mission", cascade="all, delete-orphan")
    replay_frames = relationship("ReplayFrame", back_populates="mission", cascade="all, delete-orphan")
