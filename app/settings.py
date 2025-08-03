from pydantic_settings import BaseSettings


class DatabaseSettings(BaseSettings):
    url: str
    echo: bool = False

class RedisSettings(BaseSettings):
    host: str
    # password: str

class CelerySettings(BaseSettings):
    broker_url: str
    result_backend: str

class ProjectSettings(BaseSettings):
    db: DatabaseSettings
    redis: RedisSettings

