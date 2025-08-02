from contextlib import asynccontextmanager
from typing import AsyncGenerator, AsyncIterator, List, Type
from uuid import UUID
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlmodel.ext.asyncio.session import AsyncSession
from app.models import BaseSQLModel, TBaseSQLModel
from app.settings import DatabaseSettings
from app.logger import LoggerProvider
from dataclasses import asdict
logger = LoggerProvider.get_logger(__name__)

class Database:
    def __init__(self, settings: DatabaseSettings):
        # 异步引擎配置
        self._settings = settings

    async def __aenter__(self) -> "Database":
        logger.critical(f"__aenter__ Connecting to database: {self._settings.url}")
        # asdict(self._settings).pop("url")
        self.engine = create_async_engine(self._settings.url, **self._settings.model_dump(exclude=["url"]))
        self.async_session_factory = async_sessionmaker(
            bind=self.engine,
            class_=AsyncSession,
            expire_on_commit=False
        )
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        logger.critical(f"__aexit__ Disconnecting from database: {self._settings.url}")
        await self.disconnect()

    async def disconnect(self) -> None:
        """关闭所有数据库连接"""
        if self.engine:
            await self.engine.dispose()

    async def truncate_tables(self, tables: List[Type[TBaseSQLModel]]):
        """
        清空指定的表（truncate），适用于测试场景。
        """
        async with self.scope_session() as session:
            for table in tables:
                table_name = table.__tablename__
                # SQLite 不支持 TRUNCATE，使用 DELETE
                await session.execute(text(f"DELETE FROM {table_name}"))

    @asynccontextmanager
    async def scope_session(self) -> AsyncIterator[AsyncSession]:
        session: AsyncSession = self.async_session_factory()
        try:
            print(f"start yeild session id: {id(session)}")
            yield session
            print(f"end yeild session id: {id(session)} commit")
            await session.commit()
        except Exception:
            print(f"session id: {id(session)} rollback")
            await session.rollback()
            raise
        finally:
            print(f"session id: {id(session)} close")
            await session.close()
    

    async def create_all_tables(self):
        async with self.engine.begin() as conn:  # type: ignore
            return await conn.run_sync(BaseSQLModel.metadata.create_all)

    async def drop_all_tables(self):
        async with self.engine.begin() as conn:  # type: ignore
            return await conn.run_sync(BaseSQLModel.metadata.drop_all)