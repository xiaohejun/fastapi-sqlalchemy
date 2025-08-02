"""Application module."""

from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.depends_containers import DependsContainer
from app import endpoints
from app.logger import LoggerProvider
logger = LoggerProvider.get_logger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    await app.container.init_resources()
    db = await app.container.db()
    logger.critical(f"lifespan db id: {id(db)}")
    await db.create_all_tables()
    yield
    await app.container.shutdown_resources()


def create_app() -> FastAPI:
    container = DependsContainer()
    app = FastAPI(
        lifespan=lifespan
    )
    app.container = container
    app.include_router(endpoints.router)
    return app


app = create_app()