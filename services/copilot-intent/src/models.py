from pydantic import BaseModel, Field
from typing import Optional
import uuid
from datetime import datetime, timezone


class ObjectiveSpec(BaseModel):
    type: str
    sector: Optional[str] = None
    priority: int = 1


class ConstraintSpec(BaseModel):
    type: str
    value: Optional[float] = None
    min_reserve: Optional[float] = None


class MissionContext(BaseModel):
    mission_id: str = ""
    active_teams: list[str] = []
    asset_count: int = 0
    current_tick: int = 0
    active_constraints: list[str] = []


class StructuredIntent(BaseModel):
    objectives: list[ObjectiveSpec] = []
    constraints: list[ConstraintSpec] = []
    priority: str = "medium"
    confidence: float = 0.0


class Explanation(BaseModel):
    explanation_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    event_id: str = ""
    entity_id: str = ""
    text: str = ""
    decision_rationale: str = ""
    alternatives_considered: list[str] = []
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
