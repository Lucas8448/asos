from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.api.health import router as health_router
from src.api.missions import router as missions_router
from src.api.assets import router as assets_router
from src.api.teams import router as teams_router
from src.api.objectives import router as objectives_router
from src.api.constraints import router as constraints_router
from src.api.threat_zones import router as threat_zones_router
from src.api.sim import router as sim_router
from src.api.ws import router as ws_router
from src.api.zones import router as zones_router
from src.api.replay import router as replay_router
from src.api.metrics import router as metrics_router
from src.db import engine
from src.models import Base


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


app = FastAPI(title="ASOS Sim Engine", lifespan=lifespan)

app.include_router(health_router)
app.include_router(missions_router)
app.include_router(assets_router)
app.include_router(teams_router)
app.include_router(objectives_router)
app.include_router(constraints_router)
app.include_router(threat_zones_router)
app.include_router(sim_router)
app.include_router(ws_router)
app.include_router(zones_router)
app.include_router(replay_router)
app.include_router(metrics_router)
