"""Team entity — operational teams with sector assignment."""

import uuid

from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base


class Team(Base):
    __tablename__ = "teams"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    mission_id: Mapped[str] = mapped_column(String(36), ForeignKey("missions.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    type: Mapped[str] = mapped_column(String(20), nullable=False)  # isr/relay/decoy/ground
    leader_asset_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("assets.id"), nullable=True)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="standby")  # standby/active/degraded/disbanded

    mission = relationship("Mission", back_populates="teams")
    assets = relationship("Asset", back_populates="team", foreign_keys="Asset.team_id")
    assignments = relationship("Assignment", back_populates="team", cascade="all, delete-orphan")
