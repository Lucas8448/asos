from datetime import datetime

from pydantic import BaseModel, ConfigDict


class MissionCreate(BaseModel):
    name: str
    seed: int = 42


class MissionUpdate(BaseModel):
    status: str | None = None
    name: str | None = None


class MissionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    status: str
    seed: int
    created_at: datetime | None = None
    updated_at: datetime | None = None
