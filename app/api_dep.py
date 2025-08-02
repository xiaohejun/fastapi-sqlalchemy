from typing import AsyncIterator
from fastapi import Depends, Request
from app.database import Database
from app.services import UserService
from app.depends_containers import DependsContainer
from app.logger import LoggerProvider
logger = LoggerProvider.get_logger(__name__)

async def get_dep_container(request: Request):
    yield request.app.container

async def get_user_service(
    container: DependsContainer = Depends(get_dep_container),
) -> AsyncIterator[UserService]:
    db : Database = await container.db()
    logger.critical(f"get_user_service called, db id: {id(db)}")    
    async with db.scope_session() as session:
        user_service: UserService = await container.user_service(user_repository=container.user_repository(session=session))
        yield user_service
