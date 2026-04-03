from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel

from src.planning.decomposer import MissionDecomposer

router = APIRouter(prefix="/api/v1/missions")

_decomposer = MissionDecomposer()


class SectorIn(BaseModel):
    x1: float
    y1: float
    x2: float
    y2: float


class RegionIn(BaseModel):
    x1: float
    y1: float
    x2: float
    y2: float


class TeamIn(BaseModel):
    id: str
    role: str
    sector: SectorIn


class ObjectiveIn(BaseModel):
    id: str
    region: RegionIn
    priority: int


class ConstraintParams(BaseModel):
    center_x: float | None = None
    center_y: float | None = None
    radius: float | None = None
    min_pct: float | None = None


class ConstraintIn(BaseModel):
    id: str
    type: str
    params: dict[str, Any]
    is_hard: bool


class AssetIn(BaseModel):
    id: str
    pos: tuple[float, float]
    asset_class: str
    battery: float
    state: str


class DecomposeRequest(BaseModel):
    teams: list[TeamIn]
    objectives: list[ObjectiveIn]
    constraints: list[ConstraintIn]
    assets: list[AssetIn]


class TeamAssignmentOut(BaseModel):
    team_id: str
    sector: tuple[float, float, float, float]
    objective_ids: list[str]
    asset_ids: list[str]


class MissionPlanOut(BaseModel):
    mission_id: str
    team_assignments: list[TeamAssignmentOut]
    unassigned_objectives: list[str]


@router.post("/{mission_id}/decompose")
async def decompose_mission(mission_id: str, body: DecomposeRequest) -> MissionPlanOut:
    mission = {"id": mission_id, "name": mission_id, "status": "planning"}
    teams = [t.model_dump() for t in body.teams]
    objectives = [o.model_dump() for o in body.objectives]
    constraints = [c.model_dump() for c in body.constraints]
    assets = [a.model_dump() for a in body.assets]

    plan = _decomposer.decompose(mission, teams, objectives, constraints, assets)

    return MissionPlanOut(
        mission_id=plan.mission_id,
        team_assignments=[
            TeamAssignmentOut(
                team_id=ta.team_id,
                sector=ta.sector,
                objective_ids=ta.objective_ids,
                asset_ids=ta.asset_ids,
            )
            for ta in plan.team_assignments
        ],
        unassigned_objectives=plan.unassigned_objectives,
    )
