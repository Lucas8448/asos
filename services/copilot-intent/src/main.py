from contextlib import asynccontextmanager
from fastapi import FastAPI

from src.api.health import router as health_router
from src.api.intent import router as intent_router
from src.api.explain import router as explain_router
from src.llm.mock_provider import MockLLMProvider


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.llm_provider = MockLLMProvider()
    yield


app = FastAPI(title="copilot-intent", version="0.1.0", lifespan=lifespan)

app.include_router(health_router)
app.include_router(intent_router)
app.include_router(explain_router)
