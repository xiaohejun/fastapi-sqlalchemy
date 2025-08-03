from typing import AsyncGenerator, AsyncIterator, Iterator
import pytest_asyncio
import pytest
from httpx import ASGITransport, AsyncClient
from app.api.app import create_app
from asgi_lifespan import LifespanManager
from testcontainers.redis import RedisContainer
import os
from app.logger_provider import LoggerProvider
logger = LoggerProvider.get_logger(__name__)

@pytest.fixture(scope="session")
def redis_container() -> Iterator[RedisContainer]:
    with RedisContainer("redis:latest") as redis_container:
        os.environ["REDIS_HOST"] = redis_container.get_container_host_ip()
        os.environ["REDIS_PORT"] = str(redis_container.get_exposed_port(6379))
        yield redis_container
    logger.warning("Redis container stopped")


@pytest_asyncio.fixture(scope="session")
async def async_client(redis_container)-> AsyncGenerator[AsyncClient, None]:
    """
    应用程序依赖于生命周期事件， AsyncClient 将不会触发这些事件。
    为了确保它们被触发，需要使用 florimondmanca/asgi-lifespan 中的 LifespanManager 。
    Yields:
        AsyncClient: 异步客户端
    """
    # TODO: 覆盖Container
    app = create_app()
    
    async with LifespanManager(app) as lifespan:
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as ac:
                yield ac