import asyncio

from fastapi import APIRouter, HTTPException

from src.engine.sim_loop import SimLoop

router = APIRouter(prefix="/api/v1/sim", tags=["sim"])

sim_loop = SimLoop()


@router.post("/start")
async def start_sim():
    if sim_loop.running:
        raise HTTPException(status_code=409, detail="Simulation already running")
    await sim_loop.start()
    asyncio.create_task(sim_loop.run())
    return {"status": "started"}


@router.post("/stop")
async def stop_sim():
    await sim_loop.stop()
    return {"status": "stopped"}


@router.get("/status")
async def sim_status():
    return await sim_loop.get_status()
