import json
from fastapi import APIRouter, Request, Query
from pydantic import BaseModel
from typing import Optional
from sqlalchemy import select, desc
from src.models import MissionContext
import src.db as _db

router = APIRouter()


class IntentRequest(BaseModel):
    text: str
    mission_id: Optional[str] = None


@router.post("/api/v1/intent/parse")
async def parse_intent(request: Request, body: IntentRequest):
    provider = request.app.state.llm_provider
    context = MissionContext(mission_id=body.mission_id or "")
    result = await provider.parse_intent(body.text, context)

    async with _db.async_session() as session:
        record = _db.IntentRecord(
            text=body.text,
            mission_id=body.mission_id or "",
            objectives_json=json.dumps([o.model_dump() for o in result.objectives]),
            constraints_json=json.dumps([c.model_dump() for c in result.constraints]),
            priority=result.priority,
            confidence=result.confidence,
        )
        session.add(record)
        await session.commit()

    return result.model_dump()


@router.get("/api/v1/intent/history")
async def intent_history(page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100)):
    async with _db.async_session() as session:
        stmt = (
            select(_db.IntentRecord)
            .order_by(desc(_db.IntentRecord.created_at))
            .offset((page - 1) * size)
            .limit(size)
        )
        rows = await session.execute(stmt)
        records = rows.scalars().all()

    return [
        {
            "id": r.id,
            "text": r.text,
            "mission_id": r.mission_id,
            "objectives": json.loads(r.objectives_json) if r.objectives_json else [],
            "constraints": json.loads(r.constraints_json) if r.constraints_json else [],
            "priority": r.priority,
            "confidence": r.confidence,
            "created_at": r.created_at.isoformat() if r.created_at else None,
        }
        for r in records
    ]
