"""Constraint entity — a rule or limit on mission execution."""

import uuid

from sqlalchemy import String, Text, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base


class Constraint(Base):
    __tablename__ = "constraints"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    mission_id: Mapped[str] = mapped_column(String(36), ForeignKey("missions.id"), nullable=False)
    type: Mapped[str] = mapped_column(String(50), nullable=False)  # battery_reserve/no_fly/comms_range
    params_json: Mapped[str] = mapped_column(Text, nullable=False, default="{}")
    is_hard: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    mission = relationship("Mission", back_populates="constraints")
