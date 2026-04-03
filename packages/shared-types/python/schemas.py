"""ASOS Shared Event Schemas — Python Pydantic Models.
Mirrors TypeScript Zod schemas exactly. Do NOT diverge field names.
"""
from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class Position(BaseModel):
    x: float
    y: float


class Sector(BaseModel):
    x1: float
    y1: float
    x2: float
    y2: float


class MissionCommandEvent(BaseModel):
    event_type: Literal["mission_command"]
    mission_id: str
    command: Literal["start", "pause", "resume", "abort"]
    issued_by: str
    timestamp: float


class OverrideCommandEvent(BaseModel):
    event_type: Literal["override_command"]
    mission_id: str
    target_entity_id: str
    target_entity_type: str
    action: str
    params: dict[str, Any]
    timestamp: float


class ConstraintUpdateEvent(BaseModel):
    event_type: Literal["constraint_update"]
    mission_id: str
    constraint_id: str
    constraint_type: str
    params: dict[str, Any]
    timestamp: float


class MissionCreatedEvent(BaseModel):
    event_type: Literal["mission_created"]
    entity_id: str
    mission_id: str
    name: str
    seed: int
    timestamp: float


class TeamAssignedEvent(BaseModel):
    event_type: Literal["team_assigned"]
    entity_id: str
    team_id: str
    mission_id: str
    sector: Sector
    role: str
    asset_ids: list[str]
    timestamp: float


class AssetTaskedEvent(BaseModel):
    event_type: Literal["asset_tasked"]
    entity_id: str
    asset_id: str
    team_id: str
    task_type: str
    waypoint: Position
    timestamp: float


class AssetLostEvent(BaseModel):
    event_type: Literal["asset_lost"]
    entity_id: str
    asset_id: str
    reason: str
    last_position: Position
    timestamp: float


class ObjectiveCompletedEvent(BaseModel):
    event_type: Literal["objective_completed"]
    entity_id: str
    objective_id: str
    mission_id: str
    completed_by: list[str]
    timestamp: float


class ReplanTriggeredEvent(BaseModel):
    event_type: Literal["replan_triggered"]
    entity_id: str
    team_id: str
    reason: str
    priority: Literal["high", "medium", "low"]
    timestamp: float


class AssetTelemetryEvent(BaseModel):
    event_type: Literal["asset_telemetry"]
    asset_id: str
    timestamp: float
    position: Position
    battery: float = Field(ge=0.0, le=1.0)
    comms_quality: float = Field(ge=0.0, le=1.0)
    state: Literal[
        "idle",
        "transit",
        "execute",
        "return_to_base",
        "lost_link",
        "emergency_land",
        "waiting",
        "shadow",
        "decoy_run",
    ]
    heading: float
    speed: float
    sensor_contacts: list[str]


class AlertEvent(BaseModel):
    event_type: Literal["alert"]
    alert_id: str
    severity: Literal["info", "warning", "critical"]
    type: str
    message: str
    entity_id: str
    timestamp: float


class ExplanationEvent(BaseModel):
    event_type: Literal["explanation"]
    explanation_id: str
    session_id: str
    entity_id: str
    entity_type: str
    what: str
    why: str
    what_changed: str
    what_next: str
    confidence: float = Field(ge=0.0, le=1.0)
    timestamp: float


CommandTopicEvent = MissionCommandEvent | OverrideCommandEvent | ConstraintUpdateEvent
DomainTopicEvent = (
    MissionCreatedEvent
    | TeamAssignedEvent
    | AssetTaskedEvent
    | AssetLostEvent
    | ObjectiveCompletedEvent
    | ReplanTriggeredEvent
)
