import asyncio
from beanie import init_beanie
from contextlib import asynccontextmanager
from fastapi import FastAPI
from motor.motor_asyncio import AsyncIOMotorClient

from config import MONGODB_HOST, MONGODB_PORT, MONGODB_DATABASE, USES_RATE_LIMITER
from middlewares.rate_limiter import process_request_queue
from models.backtest import Backtest


@asynccontextmanager
async def app_lifespan(_app: FastAPI):
    # Init MongoDB client
    motor_client = AsyncIOMotorClient(f"mongodb://{MONGODB_HOST}:{MONGODB_PORT}/{MONGODB_DATABASE}")
    await init_beanie(motor_client.get_default_database(), document_models=[Backtest])

    # Run background task that processes requests for rate limiter
    if USES_RATE_LIMITER:
        asyncio.create_task(process_request_queue())

    yield
    motor_client.close()
