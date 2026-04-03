import pytest
import src.db as _db
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession


@pytest.fixture(autouse=True)
async def test_db(tmp_path):
    db_path = tmp_path / "test.db"
    test_engine = create_async_engine(f"sqlite+aiosqlite:///{db_path}", echo=False)
    test_session_factory = async_sessionmaker(test_engine, class_=AsyncSession, expire_on_commit=False)

    async with test_engine.begin() as conn:
        await conn.run_sync(_db.Base.metadata.create_all)

    original_engine = _db.engine
    original_session = _db.async_session
    _db.engine = test_engine
    _db.async_session = test_session_factory

    yield test_session_factory

    _db.engine = original_engine
    _db.async_session = original_session
    await test_engine.dispose()
