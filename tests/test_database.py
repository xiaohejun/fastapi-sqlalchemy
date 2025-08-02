import pytest
import pytest_asyncio
from sqlalchemy import text
from app.database import Database
from app.settings import DatabaseSettings
from app.models import User

@pytest.fixture(scope="module")
def db_settings():
    return DatabaseSettings(url="sqlite+aiosqlite:///./test_test.db", echo=False)

@pytest_asyncio.fixture(scope="module")
async def db(db_settings):
    database = Database(db_settings)
    await database.create_all_tables()
    yield database
    await database.drop_all_tables()
    await database.disconnect()

@pytest_asyncio.fixture(autouse=True)
async def clear_user_table(db: Database):
    # 测试前清空
    await db.truncate_tables([User])
    yield
    # 测试后清空
    await db.truncate_tables([User])

async def test_create_user(db: Database):
    user = User(username="testuser", password_hash="pw")
    async with db.scope_session() as session:
        session.add(user)
        await session.flush([user])
        await session.refresh(user)
        assert user.id is not None
    return user.id

async def test_read_user(db: Database):
    # 重新创建一个用户用于测试
    user = User(username="testuser", password_hash="pw")
    user_id = None
    async with db.scope_session() as session:
        session.add(user)
        await session.flush([user])
        await session.refresh(user)
        user_id = user.id

    async with db.scope_session() as session:
        db_user = await session.get(User, user_id)
        assert db_user is not None
        assert db_user.username == "testuser"

async def test_update_user(db: Database):
    user = User(username="testuser", password_hash="pw")
    user_id = None
    async with db.scope_session() as session:
        session.add(user)
        await session.flush([user])
        await session.refresh(user)
        user_id = user.id

    async with db.scope_session() as session:
        db_user = await session.get(User, user_id)
        db_user.username = "updateduser"
        await session.flush([db_user])
        await session.refresh(db_user)
        assert db_user.username == "updateduser"

async def test_delete_user(db: Database):
    user = User(username="testuser", password_hash="pw")
    user_id = None
    async with db.scope_session() as session:
        session.add(user)
        await session.flush([user])
        await session.refresh(user)
        user_id = user.id

    async with db.scope_session() as session:
        db_user = await session.get(User, user_id)
        await session.delete(db_user)
        await session.commit()
    async with db.scope_session() as session:
        db_user = await session.get(User, user_id)
        assert db_user is None

async def test_disconnect(db):
    await db.disconnect()
    assert db.engine.pool._disposed
