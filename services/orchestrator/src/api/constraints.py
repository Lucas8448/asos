from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(prefix="/api/v1/constraints")

_current_status: dict[str, Any] = {
    "reserve": {"satisfied": True, "reserve_count": 0, "required": 0},
    "violations": [],
    "relay": [],
}


class ReserveStatus(BaseModel):
    satisfied: bool
    reserve_count: int
    required: int


class ViolationOut(BaseModel):
    team_id: str
    asset_id: str
    zone_id: str
    pos: tuple[float, float]


class ConstraintStatusResponse(BaseModel):
    reserve: ReserveStatus
    violations: list[ViolationOut]
    relay: list[str]


@router.get("/status")
async def get_constraint_status() -> ConstraintStatusResponse:
    return ConstraintStatusResponse(**_current_status)
