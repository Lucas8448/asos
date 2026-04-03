from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.db import get_db
from src.models.threat_zone import ThreatZone
from src.schemas.threat_zone import ThreatZoneCreate, ThreatZoneResponse

router = APIRouter(prefix="/api/v1/threat-zones", tags=["threat-zones"])


@router.post("", status_code=201, response_model=ThreatZoneResponse)
async def create_threat_zone(body: ThreatZoneCreate, db: AsyncSession = Depends(get_db)):
    tz = ThreatZone(
        mission_id=body.mission_id,
        type=body.type,
        center_x=body.center_x,
        center_y=body.center_y,
        radius_m=body.radius_m,
        intensity=body.intensity,
        active=body.active,
    )
    db.add(tz)
    await db.flush()
    await db.refresh(tz)
    return tz


@router.get("", response_model=list[ThreatZoneResponse])
async def list_threat_zones(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ThreatZone))
    return result.scalars().all()


@router.get("/{zone_id}", response_model=ThreatZoneResponse)
async def get_threat_zone(zone_id: str, db: AsyncSession = Depends(get_db)):
    zone = await db.get(ThreatZone, zone_id)
    if not zone:
        raise HTTPException(status_code=404, detail="Threat zone not found")
    return zone
