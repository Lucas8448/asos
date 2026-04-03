"""ThreatZone entity — exclusion or signal degradation area."""

import uuid

from sqlalchemy import String, Float, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base


class ThreatZone(Base):
    __tablename__ = "threat_zones"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    mission_id: Mapped[str] = mapped_column(String(36), ForeignKey("missions.id"), nullable=False)
    type: Mapped[str] = mapped_column(String(30), nullable=False)  # exclusion/signal_degradation
    center_x: Mapped[float] = mapped_column(Float, nullable=False)
    center_y: Mapped[float] = mapped_column(Float, nullable=False)
    radius_m: Mapped[float] = mapped_column(Float, nullable=False)
    intensity: Mapped[float] = mapped_column(Float, nullable=False, default=1.0)  # 0.0-1.0
    active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    mission = relationship("Mission", back_populates="threat_zones")
