from pydantic import BaseModel, ConfigDict


class TeamCreate(BaseModel):
    mission_id: str
    name: str
    type: str
    leader_asset_id: str | None = None


class TeamResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    mission_id: str
    name: str
    type: str
    leader_asset_id: str | None = None
    status: str
