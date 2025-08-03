"""Containers module."""

import asyncio
from contextlib import asynccontextmanager
from logging import config
from typing import AsyncIterator, Type, Union
from dependency_injector import containers, providers
from pathlib import Path

from app.database import Database
from app.repositories import UserRepository
from app.services import RedisService, UserService
from app.settings import DatabaseSettings, RedisSettings, ProjectSettings
from sqlmodel.ext.asyncio.session import AsyncSession
from app.redis_pool import init_redis_pool
from app.logger_provider import LoggerProvider
import redis
logger = LoggerProvider.get_logger(__name__)

ServiceT = Union[UserService, RedisService]

class DependsContainer(containers.DeclarativeContainer):

    wiring_config = containers.WiringConfiguration(packages=["app"])

    config = providers.Configuration()
    config.from_yaml(Path(__file__).parent.parent / "config.yml", required=True, envs_required=True)

    db = providers.Resource(Database, settings=DatabaseSettings(**config.db()))

    redis_pool = providers.Resource(
        init_redis_pool,
        settings=RedisSettings(**config.redis())
    )

    user_repository = providers.Factory(
        UserRepository,
    )

    user_service = providers.Factory(
        UserService,
        redis=redis_pool
    )

    redis_service = providers.Factory(
        RedisService,
        redis=redis_pool,
    )


class DependsContainerHelper:
    """
    依赖容器助手类，用于获取服务实例。
    """
    def __init__(self, container: DependsContainer) -> None:
        self.container = container

    async def db(self) -> Database:
        return await self.container.db()

    async def redis_pool(self) -> redis.asyncio.Redis:
        return await self.container.redis_pool()

    @asynccontextmanager
    async def get_service(self, service_cls: Type[ServiceT]) -> AsyncIterator[ServiceT]:
        """
        工厂方法获取服务实例。
        :param service_cls: 服务类
        :return: 服务实例
        """
        db: Database = await self.db()
        if service_cls == UserService:
            async with db.scope_session() as session:
                user_service: UserService = await self.container.user_service(user_repository=self.container.user_repository(session=session))
                yield user_service
        elif service_cls == RedisService:
            redis_service: RedisService = await self.container.redis_service()
            yield redis_service
        else:
            raise ValueError(f"Unsupported service class: {service_cls}")


async def test_01(container: DependsContainer) -> None:
    async with DependsContainerHelper(container).get_service(UserService) as user_service:
        logger.info(f"test_01 called, user_service id: {id(user_service)}, user_repository id: {id(user_service._repository)}, session id: {id(user_service._repository.session)}")
        await user_service.create_user()
    
async def test_02(container: DependsContainer) -> None:
    async with DependsContainerHelper(container).get_service(UserService) as user_service:
        logger.info(f"test_02 called, user_service id: {id(user_service)}, user_repository id: {id(user_service._repository)}, session id: {id(user_service._repository.session)}")
        users = await user_service.get_users()
        logger.info(f"Users: {users}")

async def test_03(container: DependsContainer) -> None:
    async with DependsContainerHelper(container).get_service(RedisService) as redis_service:
        await redis_service.test()


async def main():
    import os
    logger.info(f"{os.getenv("REDIS_HOST")}")
    container = DependsContainer()
    logger.error(f"hj_dbg 0 container id: {id(container)}")
    logger.error(f"hj_dbg 1 config: {container.config()}")
    container.wire(modules=[__name__])
    await container.init_resources()
    logger.error(f"hj_dbg 4 db id: {id(container.db())}")
    db: Database = await container.db()
    await db.create_all_tables()
    # await test()
    await test_01(container=container)
    # await test_02(container)
    await test_03(container=container)
    await test_03(container=container)
    await container.shutdown_resources()



if __name__ == "__main__":
    import os
    os.environ["REDIS_HOST"] = "127.0.0.1"
    asyncio.run(main())
