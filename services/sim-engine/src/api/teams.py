from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.db import get_db
from src.models.team import Team
from src.schemas.team import TeamCreate, TeamResponse

router = APIRouter(prefix="/api/v1/teams", tags=["teams"])


@router.post("", status_code=201, response_model=TeamResponse)
async def create_team(body: TeamCreate, db: AsyncSession = Depends(get_db)):
    team = Team(
        mission_id=body.mission_id,
        name=body.name,
        type=body.type,
        leader_asset_id=body.leader_asset_id,
    )
    db.add(team)
    await db.flush()
    await db.refresh(team)
    return team


@router.get("", response_model=list[TeamResponse])
async def list_teams(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Team))
    return result.scalars().all()


@router.get("/{team_id}", response_model=TeamResponse)
async def get_team(team_id: str, db: AsyncSession = Depends(get_db)):
    team = await db.get(Team, team_id)
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    return team
