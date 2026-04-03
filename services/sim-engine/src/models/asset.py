"""Asset entity — autonomous vehicle with class, state, and capabilities."""

import uuid

from sqlalchemy import String, Integer, Float, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base


class Asset(Base):
    __tablename__ = "assets"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    asset_class: Mapped[str] = mapped_column(String(20), nullable=False)  # scout/relay/observer
    team_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("teams.id"), nullable=True)
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="idle")
    autonomy_level: Mapped[int] = mapped_column(Integer, nullable=False, default=3)  # 1-5
    speed: Mapped[float] = mapped_column(Float, nullable=False, default=5.0)  # km/tick
    range_m: Mapped[float] = mapped_column(Float, nullable=False, default=50000.0)  # meters
    battery_capacity: Mapped[float] = mapped_column(Float, nullable=False, default=1.0)  # 0.0-1.0

    team = relationship("Team", back_populates="assets", foreign_keys=[team_id])
    sensors = relationship("Sensor", back_populates="asset", cascade="all, delete-orphan")
    assignments = relationship("Assignment", back_populates="asset", cascade="all, delete-orphan")
