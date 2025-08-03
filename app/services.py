"""Services module."""

from uuid import uuid4
from typing import Iterator

from app.repositories import UserRepository
from app.models import User
from app.logger_provider import LoggerProvider
logger = LoggerProvider.get_logger(__name__)
from redis.asyncio import Redis

class UserService:

    def __init__(self, user_repository: UserRepository, redis: Redis) -> None:
        self._redis: Redis = redis
        assert isinstance(self._redis, Redis), f"redis must be an instance of redis.asyncio.Redis, but got {type(self._redis)}"
        logger.warning(f"UserService initialized with redis id: {id(self._redis)}, type: {type(self._redis)}")
        self._repository: UserRepository = user_repository
        logger.info(f"UserService initialized with repository id: {id(self._repository)}, type: {type(self._repository)}")

    async def get_users(self) -> Iterator[User]:
        return await self._repository.get_all()

    async def get_user_by_id(self, user_id: int) -> User:
        return await self._repository.get_by_id(user_id)

    async def create_user(self) -> User:
        await self._redis.set("test_key", "test_value")
        logger.info(f"test_key set to test_value")
        test_value = await self._redis.get("test_key")
        logger.info(f"test_key value: {test_value}")
        uid = uuid4()
        return await self._repository.add(username=f"test_user{uid.hex[:3]}", password_hash="pwd")

    async def delete_user_by_id(self, user_id: int) -> None:
        return await self._repository.delete_by_id(user_id)
    

class RedisService:
    def __init__(self, redis: Redis) -> None:
        self._redis: Redis = redis
        assert isinstance(self._redis, Redis), f"redis must be an instance of redis.asyncio.Redis, but got {type(self._redis)}"
        logger.warning(f"RedisService initialized with redis id: {id(self._redis)}, type: {type(self._redis)}")

    async def test(self):
        logger.info(f"RedisService test")
        await self._redis.set("test_key", "test_value")
        test_value = await self._redis.get("test_key")
        logger.info(f"test_key value: {test_value}")
        return test_value