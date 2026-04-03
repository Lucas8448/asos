import asyncio
import os
import tempfile

import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from src.models import Base


@pytest.fixture(autouse=True)
async def _test_db(tmp_path, monkeypatch):
    db_path = tmp_path / "test.db"
    test_url = f"sqlite+aiosqlite:///{db_path}"

    test_engine = create_async_engine(test_url, echo=False)
    test_session = async_sessionmaker(test_engine, class_=AsyncSession, expire_on_commit=False)

    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    monkeypatch.setattr("src.db.engine", test_engine)
    monkeypatch.setattr("src.db.async_session", test_session)

    yield

    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await test_engine.dispose()
