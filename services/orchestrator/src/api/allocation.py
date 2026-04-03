from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel

from src.planning.allocator import AllocationError, GreedyAllocator

router = APIRouter(prefix="/api/v1/allocation")

_current_allocation: dict[str, list[str]] = {}
_allocator = GreedyAllocator()


class Sector(BaseModel):
    x1: float
    y1: float
    x2: float
    y2: float


class TeamIn(BaseModel):
    id: str
    role: str
    sector: Sector


class AssetIn(BaseModel):
    id: str
    pos: tuple[float, float]
    asset_class: str
    battery: float
    state: str
    comms_quality: float


class ObjectiveIn(BaseModel):
    id: str
    pos: tuple[float, float]


class AllocationRequest(BaseModel):
    teams: list[TeamIn]
    assets: list[AssetIn]
    objectives: list[ObjectiveIn]


class AllocationResponse(BaseModel):
    allocation: dict[str, list[str]]


@router.get("")
async def get_allocation() -> AllocationResponse:
    return AllocationResponse(allocation=_current_allocation)


@router.post("/run")
async def run_allocation(body: AllocationRequest) -> AllocationResponse:
    global _current_allocation
    teams = [t.model_dump() for t in body.teams]
    assets = [a.model_dump() for a in body.assets]
    objectives = [o.model_dump() for o in body.objectives]
    try:
        result = _allocator.allocate(teams, assets, objectives)
    except AllocationError as e:
        from fastapi.responses import JSONResponse

        return JSONResponse(status_code=400, content={"detail": str(e)})
    _current_allocation = result
    return AllocationResponse(allocation=result)
