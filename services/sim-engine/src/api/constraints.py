from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.db import get_db
from src.models.constraint import Constraint
from src.schemas.constraint import ConstraintCreate, ConstraintResponse

router = APIRouter(prefix="/api/v1/constraints", tags=["constraints"])


@router.post("", status_code=201, response_model=ConstraintResponse)
async def create_constraint(body: ConstraintCreate, db: AsyncSession = Depends(get_db)):
    constraint = Constraint(
        mission_id=body.mission_id,
        type=body.type,
        params_json=body.params_json,
        is_hard=body.is_hard,
    )
    db.add(constraint)
    await db.flush()
    await db.refresh(constraint)
    return constraint


@router.get("", response_model=list[ConstraintResponse])
async def list_constraints(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Constraint))
    return result.scalars().all()


@router.get("/{constraint_id}", response_model=ConstraintResponse)
async def get_constraint(constraint_id: str, db: AsyncSession = Depends(get_db)):
    constraint = await db.get(Constraint, constraint_id)
    if not constraint:
        raise HTTPException(status_code=404, detail="Constraint not found")
    return constraint
