from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.db import get_db
from src.models.objective import Objective
from src.schemas.objective import ObjectiveCreate, ObjectiveResponse

router = APIRouter(prefix="/api/v1/objectives", tags=["objectives"])


@router.post("", status_code=201, response_model=ObjectiveResponse)
async def create_objective(body: ObjectiveCreate, db: AsyncSession = Depends(get_db)):
    objective = Objective(
        mission_id=body.mission_id,
        type=body.type,
        description=body.description,
        region_geojson=body.region_geojson,
        priority=body.priority,
    )
    db.add(objective)
    await db.flush()
    await db.refresh(objective)
    return objective


@router.get("", response_model=list[ObjectiveResponse])
async def list_objectives(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Objective))
    return result.scalars().all()


@router.get("/{objective_id}", response_model=ObjectiveResponse)
async def get_objective(objective_id: str, db: AsyncSession = Depends(get_db)):
    objective = await db.get(Objective, objective_id)
    if not objective:
        raise HTTPException(status_code=404, detail="Objective not found")
    return objective
