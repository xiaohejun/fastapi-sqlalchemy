"""Repositories module."""


from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select

from app import logger_provider
from app.models import User
from app.logger_provider import LoggerProvider

logger_provider = LoggerProvider.get_logger(__name__)


class NotFoundError(Exception):

    entity_name: str

    def __init__(self, entity_id):
        super().__init__(f"{self.entity_name} not found, id: {entity_id}")


class UserNotFoundError(NotFoundError):

    entity_name: str = "User"


class UserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        logger_provider.info(f"UserRepository initialized with session id: {id(self.session)}, type: {type(self.session)}")
        assert isinstance(self.session, AsyncSession), f"session must be an instance of sqlalchemy.orm.AsyncSession, but got {type(self.session)}"

    async def get_all(self) -> list[User]:
        result = await self.session.exec(select(User))
        return result.all()

    async def get_by_id(self, user_id: int) -> User:
        user = await self.session.query(User).filter(User.id == user_id).first()
        if not user:
            raise UserNotFoundError(user_id)
        return user

    async def add(self, username: str, password_hash: str, is_active: bool = True) -> User:
        user = User(username=username, password_hash=password_hash, is_active=is_active)
        print(f"Adding user: {user}, id: {id(user)}")
        print(f"Adding User Repository session id: {id(self.session)}, type: {type(self.session)}")
        self.session.add(user)
        # self.session.commit()
        await self.session.flush()
        await self.session.refresh(user)
        return user

    async def delete_by_id(self, user_id: int) -> None:
        entity: User = await self.session.query(User).filter(User.id == user_id).first()
        if not entity:
            raise UserNotFoundError(user_id)
        await self.session.delete(entity)
        # self.session.commit()

