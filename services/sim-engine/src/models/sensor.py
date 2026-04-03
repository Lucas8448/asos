"""Sensor entity — sensor payload on an asset."""

import uuid

from sqlalchemy import String, Float, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base


class Sensor(Base):
    __tablename__ = "sensors"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    asset_id: Mapped[str] = mapped_column(String(36), ForeignKey("assets.id"), nullable=False)
    type: Mapped[str] = mapped_column(String(50), nullable=False)  # camera/radar/sigint
    range_m: Mapped[float] = mapped_column(Float, nullable=False, default=5000.0)
    fov_deg: Mapped[float] = mapped_column(Float, nullable=False, default=90.0)
    detection_probability: Mapped[float] = mapped_column(Float, nullable=False, default=0.8)

    asset = relationship("Asset", back_populates="sensors")
