from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.api.allocation import router as allocation_router
from src.api.commander import router as commander_router
from src.api.constraints import router as constraints_router
from src.api.health import router as health_router
from src.api.missions import router as missions_router
from src.commander import CommanderLoop, set_commander


@asynccontextmanager
async def lifespan(app: FastAPI):
    cmd = CommanderLoop(interval=5.0)
    set_commander(cmd)
    await cmd.start()
    yield
    await cmd.stop()


app = FastAPI(title="ASOS Orchestrator", lifespan=lifespan)

app.include_router(health_router)
app.include_router(allocation_router)
app.include_router(constraints_router)
app.include_router(missions_router)
app.include_router(commander_router)
