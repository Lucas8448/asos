from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel

from src.commander import get_commander

router = APIRouter(prefix="/api/v1/commander")


class ReplanRequest(BaseModel):
    team_id: str | None = None


@router.get("/status")
async def commander_status() -> dict[str, Any]:
    return get_commander().get_status()


@router.post("/replan")
async def commander_replan(body: ReplanRequest | None = None) -> dict[str, Any]:
    team_id = body.team_id if body else None
    return await get_commander().trigger_replan(team_id=team_id)
