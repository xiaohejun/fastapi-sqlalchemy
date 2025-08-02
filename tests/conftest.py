from typing import AsyncGenerator
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from app.application import create_app
from asgi_lifespan import LifespanManager


@pytest_asyncio.fixture(scope="session")
async def async_client()-> AsyncGenerator[AsyncClient, None]:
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