from fastapi import APIRouter, Request
from pydantic import BaseModel

router = APIRouter()


class IntentRequest(BaseModel):
    text: str
    fleet_state: dict = {}


@router.post("/api/v1/intent/parse")
async def parse_intent(request: Request, body: IntentRequest):
    provider = request.app.state.llm_provider
    result = await provider.parse_intent(body.text, body.fleet_state)
    return result
