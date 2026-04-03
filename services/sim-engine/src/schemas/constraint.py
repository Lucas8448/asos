from pydantic import BaseModel, ConfigDict


class ConstraintCreate(BaseModel):
    mission_id: str
    type: str
    params_json: str = "{}"
    is_hard: bool = True


class ConstraintResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    mission_id: str
    type: str
    params_json: str
    is_hard: bool
