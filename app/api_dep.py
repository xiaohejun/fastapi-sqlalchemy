from typing import AsyncIterator
from fastapi import Depends, Request
from app.database import Database
from app.services import UserService
from app.depends_containers import DependsContainer, DependsContainerHelper
from app.logger_provider import LoggerProvider
logger = LoggerProvider.get_logger(__name__)

async def get_dep_container(request: Request):
    yield request.app.container

async def get_user_service(
    container: DependsContainer = Depends(get_dep_container),
) -> AsyncIterator[UserService]:
    async with DependsContainerHelper(container).get_service(UserService) as user_service:
        yield user_service