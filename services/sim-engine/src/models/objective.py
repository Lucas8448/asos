"""Objective entity — a goal within a mission."""

import uuid

from sqlalchemy import String, Integer, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base


class Objective(Base):
    __tablename__ = "objectives"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    mission_id: Mapped[str] = mapped_column(String(36), ForeignKey("missions.id"), nullable=False)
    type: Mapped[str] = mapped_column(String(50), nullable=False)  # search_sector, confirm_contact, maintain_relay, preserve_reserve
    description: Mapped[str] = mapped_column(Text, nullable=False)
    region_geojson: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON string of GeoJSON
    priority: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="pending")  # pending/active/completed/failed

    mission = relationship("Mission", back_populates="objectives")
