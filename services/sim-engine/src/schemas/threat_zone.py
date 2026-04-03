from pydantic import BaseModel, ConfigDict


class ThreatZoneCreate(BaseModel):
    mission_id: str
    type: str
    center_x: float
    center_y: float
    radius_m: float
    intensity: float = 1.0
    active: bool = True


class ThreatZoneResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    mission_id: str
    type: str
    center_x: float
    center_y: float
    radius_m: float
    intensity: float
    active: bool
