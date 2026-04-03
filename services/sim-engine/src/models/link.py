"""Link entity — communication link between two assets."""

import uuid

from sqlalchemy import String, Float, Boolean, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from src.models.base import Base


class Link(Base):
    __tablename__ = "links"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    from_asset_id: Mapped[str] = mapped_column(String(36), ForeignKey("assets.id"), nullable=False)
    to_asset_id: Mapped[str] = mapped_column(String(36), ForeignKey("assets.id"), nullable=False)
    quality: Mapped[float] = mapped_column(Float, nullable=False, default=1.0)  # 0.0-1.0
    latency_ms: Mapped[int] = mapped_column(Integer, nullable=False, default=50)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
