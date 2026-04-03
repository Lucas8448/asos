from pydantic import BaseModel, ConfigDict


class ObjectiveCreate(BaseModel):
    mission_id: str
    type: str
    description: str
    region_geojson: str | None = None
    priority: int = 1


class ObjectiveResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    mission_id: str
    type: str
    description: str
    region_geojson: str | None = None
    priority: int
    status: str
