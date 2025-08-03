from app.depends_containers import DependsContainer
import asyncio
from app.logger_provider import LoggerProvider
from app.settings import CelerySettings
logger = LoggerProvider().get_logger()

import palitra
from celery import Celery
import asyncio
import time
import os


async def create_app_async():
    # container = DependsContainer()
    # settings = CelerySettings(**container.config()["celery"])
    # logger.info(f"CelerySettings: {settings}")
    # await container.init_resources()
   
    app = Celery('tasks',
        broker=settings.broker_url,
        backend=settings.result_backend,
        task_track_started=True,
        task_serializer='json',
        result_serializer='json',
        accept_content=['json'],
        worker_send_task_events=True,
    )
    app.container = container
    def on_worker_shutdown(*args, **kwargs):
        palitra.run(container.shutdown_resources())

    app.on_after_finalize.connect(on_worker_shutdown)
    return app


async def async_processing(data: str) -> dict:
    await asyncio.sleep(0.5)  # simulate async I/O
    return {"input": data, "processed": True, "timestamp": time.time()}

def create_app():
    logger.info("111111111111 create_app")
    return palitra.run(create_app_async())

app = create_app()

@app.task(name="process_async")
def process_async(data: str):
    return palitra.run(async_processing(data))

if __name__ == "__main__":
    app.worker_main(["worker", "--loglevel=info"])
