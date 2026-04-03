from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.db import get_db
from src.models.asset import Asset
from src.schemas.asset import AssetCreate, AssetResponse, AssetUpdate

router = APIRouter(prefix="/api/v1/assets", tags=["assets"])


@router.post("", status_code=201, response_model=AssetResponse)
async def create_asset(body: AssetCreate, db: AsyncSession = Depends(get_db)):
    asset = Asset(
        name=body.name,
        asset_class=body.asset_class,
        team_id=body.team_id,
        autonomy_level=body.autonomy_level,
        speed=body.speed,
        range_m=body.range_m,
        battery_capacity=body.battery_capacity,
    )
    db.add(asset)
    await db.flush()
    await db.refresh(asset)
    return asset


@router.get("", response_model=list[AssetResponse])
async def list_assets(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Asset))
    return result.scalars().all()


@router.get("/{asset_id}", response_model=AssetResponse)
async def get_asset(asset_id: str, db: AsyncSession = Depends(get_db)):
    asset = await db.get(Asset, asset_id)
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    return asset


@router.patch("/{asset_id}", response_model=AssetResponse)
async def update_asset(asset_id: str, body: AssetUpdate, db: AsyncSession = Depends(get_db)):
    asset = await db.get(Asset, asset_id)
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    updates = body.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(asset, field, value)
    await db.flush()
    await db.refresh(asset)
    return asset
