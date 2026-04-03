from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.api.allocation import router as allocation_router
from src.api.health import router as health_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield


app = FastAPI(title="ASOS Orchestrator", lifespan=lifespan)

app.include_router(health_router)
app.include_router(allocation_router)
