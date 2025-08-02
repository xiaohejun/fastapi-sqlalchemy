from contextlib import asynccontextmanager
from typing import AsyncIterator

from redis.asyncio import Redis, from_url
from app import logger
from app.settings import RedisSettings
from app.logger import LoggerProvider
logger = LoggerProvider.get_logger(__name__)

async def init_redis_pool(settings: RedisSettings) -> AsyncIterator[Redis]:
    session = from_url(f"redis://{settings.host}", encoding="utf-8", decode_responses=True)
    logger.critical(f"Redis pool get redis with id: {id(session)}, type: {type(session)}")
    yield session
    logger.critical(f"Redis pool close redis with id: {id(session)}, type: {type(session)}")
    await session.aclose()
    # await session.wait_closed()
    # await session.aclose()
