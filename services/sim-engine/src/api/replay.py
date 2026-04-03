from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from src.replay.db import ReplayFrameWriter, _get_conn
from src.replay.replay_engine import ReplayEngine
from src.replay.export import MissionExporter

router = APIRouter(prefix="/api/v1/replay", tags=["replay"])

frame_writer = ReplayFrameWriter()
replay_engine = ReplayEngine()
exporter = MissionExporter()


@router.get("/missions")
async def get_missions():
    conn = _get_conn()
    result = conn.execute("SELECT DISTINCT mission_id FROM replay_frames")
    return [row[0] for row in result.fetchall()]


@router.post("/export")
async def export_mission(mission_id: str):
    frames = exporter.export_json(mission_id)
    if not frames:
        raise HTTPException(status_code=404, detail=f"No data for mission {mission_id}")
    return JSONResponse(
        content=frames,
        headers={"Content-Disposition": f"attachment; filename={mission_id}-export.json"},
    )


class ReplayRunRequest(BaseModel):
    mission_id: str
    speed: float = 1.0


class SeekRequest(BaseModel):
    tick: int


@router.get("/frames")
async def list_frames(
    mission_id: str = Query(...),
    from_tick: int = Query(0),
    to_tick: int = Query(10000),
    limit: int = Query(100),
):
    frames = frame_writer.query_frames_paginated(mission_id, from_tick, to_tick, limit)
    return frames


@router.get("/frames/count")
async def frame_count(mission_id: str = Query(...)):
    count = frame_writer.get_frame_count(mission_id)
    return {"mission_id": mission_id, "count": count}


@router.get("/frames/{tick}")
async def get_frame(tick: int, mission_id: str = Query(...)):
    frame = frame_writer.get_full_frame(mission_id, tick)
    if not frame:
        raise HTTPException(404, f"Frame at tick {tick} not found for mission {mission_id}")
    return frame


@router.post("/run")
async def run_replay(body: ReplayRunRequest):
    session = replay_engine.start_replay(body.mission_id, body.speed)
    return {
        "session_id": session.session_id,
        "mission_id": session.mission_id,
        "total_frames": session.total_frames,
        "deterministic": session.deterministic,
    }


@router.post("/{session_id}/pause")
async def pause_replay(session_id: str):
    if not replay_engine.pause(session_id):
        raise HTTPException(404, "Session not found")
    return {"status": "paused"}


@router.post("/{session_id}/resume")
async def resume_replay(session_id: str):
    if not replay_engine.resume(session_id):
        raise HTTPException(404, "Session not found")
    return {"status": "resumed"}


@router.post("/{session_id}/seek")
async def seek_replay(session_id: str, body: SeekRequest):
    if not replay_engine.seek(session_id, body.tick):
        raise HTTPException(404, "Session not found")
    return {"status": "seeked", "tick": body.tick}


@router.get("/{session_id}/status")
async def replay_status(session_id: str):
    session = replay_engine.get_session(session_id)
    if not session:
        raise HTTPException(404, "Session not found")
    return {
        "session_id": session.session_id,
        "mission_id": session.mission_id,
        "total_frames": session.total_frames,
        "current_tick": session.current_tick,
        "speed": session.speed,
        "paused": session.paused,
        "deterministic": session.deterministic,
    }
