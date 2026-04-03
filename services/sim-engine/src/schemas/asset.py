from pydantic import BaseModel, ConfigDict


class AssetCreate(BaseModel):
    name: str
    asset_class: str
    team_id: str | None = None
    autonomy_level: int = 3
    speed: float = 5.0
    range_m: float = 50000.0
    battery_capacity: float = 1.0


class AssetUpdate(BaseModel):
    status: str | None = None
    team_id: str | None = None
    battery_capacity: float | None = None


class AssetResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    asset_class: str
    team_id: str | None = None
    status: str
    autonomy_level: int
    speed: float
    range_m: float
    battery_capacity: float
