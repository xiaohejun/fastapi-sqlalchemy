from contextlib import asynccontextmanager
from typing import AsyncIterator
import asyncio
from redis.asyncio import Redis, from_url
from app.settings import RedisSettings
from app.logger_provider import LoggerProvider
logger = LoggerProvider.get_logger(__name__)

async def init_redis_pool(settings: RedisSettings) -> AsyncIterator[Redis]:
    session = from_url(f"redis://{settings.host}", encoding="utf-8", decode_responses=True)
    logger.warning(f"Redis pool get redis with id: {id(session)}, type: {type(session)}")
    yield session
    logger.warning(f"Redis pool close redis with id: {id(session)}, type: {type(session)}")
    try:
        loop = asyncio.get_running_loop()
        if not loop.is_closed():
            logger.warning(f"Redis pool close redis with id: {id(session)}, type: {type(session)}")
            await session.aclose()
    except RuntimeError as e:
        # event loop is closed, skip closing
        logger.warning(f"Redis pool close redis with id: {id(session)}, type: {type(session)}, error: {e}")
        # TODO: 确认这样做不会资源泄漏
        pass
