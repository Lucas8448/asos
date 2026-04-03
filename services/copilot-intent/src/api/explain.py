from fastapi import APIRouter, Request
from pydantic import BaseModel

router = APIRouter()


class ExplainRequest(BaseModel):
    event: dict = {}
    context: dict = {}


@router.post("/api/v1/explain")
async def explain(request: Request, body: ExplainRequest):
    provider = request.app.state.llm_provider
    result = await provider.generate_explanation(body.event, body.context)
    return result
