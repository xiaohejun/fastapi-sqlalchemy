from pydantic_settings import BaseSettings


class DatabaseSettings(BaseSettings):
    url: str
    echo: bool = False

class RedisSettings(BaseSettings):
    host: str = "localhost"
    password: str = "password"

class ProjectSettings(BaseSettings):
    db: DatabaseSettings
    redis: RedisSettings

