from contextlib import asynccontextmanager
from fastapi import FastAPI

from src.api.health import router as health_router
from src.api.intent import router as intent_router
from src.api.explain import router as explain_router
from src.api.ws import router as ws_router
from src.llm.mock_provider import MockLLMProvider
from src.db import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    from src.config import settings
    if settings.use_copilot_sdk:
        try:
            from src.llm.copilot_provider import CopilotLLMProvider
            app.state.llm_provider = CopilotLLMProvider()
        except Exception:
            app.state.llm_provider = MockLLMProvider()
    else:
        app.state.llm_provider = MockLLMProvider()
    await init_db()
    yield


app = FastAPI(title="copilot-intent", version="0.1.0", lifespan=lifespan)

app.include_router(health_router)
app.include_router(intent_router)
app.include_router(explain_router)
app.include_router(ws_router)
