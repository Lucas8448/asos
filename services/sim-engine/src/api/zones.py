from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from src.engine.degradation_zones import DegradationZoneManager, Rect, SignalDegradationZone

router = APIRouter(prefix="/api/v1/zones", tags=["zones"])

zone_manager = DegradationZoneManager()

zone_manager.add_zone(SignalDegradationZone(
    id="zone-1", bounds=Rect(20.0, 20.0, 35.0, 35.0), degradation=0.8, active=False
))
zone_manager.add_zone(SignalDegradationZone(
    id="zone-2", bounds=Rect(60.0, 70.0, 80.0, 90.0), degradation=0.6, active=False
))


class ZoneResponse(BaseModel):
    id: str
    bounds: dict
    degradation: float
    active: bool


@router.get("")
async def list_zones():
    zones = zone_manager.list_zones()
    return [ZoneResponse(
        id=z.id,
        bounds={"x_min": z.bounds.x_min, "y_min": z.bounds.y_min, "x_max": z.bounds.x_max, "y_max": z.bounds.y_max},
        degradation=z.degradation,
        active=z.active,
    ) for z in zones]


@router.post("/{zone_id}/activate")
async def activate_zone(zone_id: str):
    if not zone_manager.activate(zone_id):
        raise HTTPException(status_code=404, detail=f"Zone {zone_id} not found")
    return {"status": "activated", "zone_id": zone_id}


@router.post("/{zone_id}/deactivate")
async def deactivate_zone(zone_id: str):
    if not zone_manager.deactivate(zone_id):
        raise HTTPException(status_code=404, detail=f"Zone {zone_id} not found")
    return {"status": "deactivated", "zone_id": zone_id}
