import json
from fastapi import APIRouter, Request
from pydantic import BaseModel
from src.models import MissionContext
import src.db as _db

router = APIRouter()


class ExplainRequest(BaseModel):
    event: dict = {}
    context: dict = {}


@router.post("/api/v1/explain")
async def explain(request: Request, body: ExplainRequest):
    provider = request.app.state.llm_provider
    ctx = MissionContext(**body.context) if body.context else MissionContext()
    result = await provider.generate_explanation(body.event, ctx)

    async with _db.async_session() as session:
        record = _db.ExplanationRecord(
            event_id=result.event_id,
            entity_id=result.entity_id,
            text=result.text,
            decision_rationale=result.decision_rationale,
            alternatives_json=json.dumps(result.alternatives_considered),
        )
        session.add(record)
        await session.commit()

    return result.model_dump()
