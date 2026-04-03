from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.db import get_db
from src.models.mission import Mission
from src.schemas.mission import MissionCreate, MissionResponse, MissionUpdate

router = APIRouter(prefix="/api/v1/missions", tags=["missions"])


@router.post("", status_code=201, response_model=MissionResponse)
async def create_mission(body: MissionCreate, db: AsyncSession = Depends(get_db)):
    mission = Mission(name=body.name, seed=body.seed)
    db.add(mission)
    await db.flush()
    await db.refresh(mission)
    return mission


@router.get("", response_model=list[MissionResponse])
async def list_missions(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Mission))
    return result.scalars().all()


@router.get("/{mission_id}", response_model=MissionResponse)
async def get_mission(mission_id: str, db: AsyncSession = Depends(get_db)):
    mission = await db.get(Mission, mission_id)
    if not mission:
        raise HTTPException(status_code=404, detail="Mission not found")
    return mission


@router.patch("/{mission_id}", response_model=MissionResponse)
async def update_mission(mission_id: str, body: MissionUpdate, db: AsyncSession = Depends(get_db)):
    mission = await db.get(Mission, mission_id)
    if not mission:
        raise HTTPException(status_code=404, detail="Mission not found")
    updates = body.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(mission, field, value)
    await db.flush()
    await db.refresh(mission)
    return mission
