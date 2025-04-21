import asyncio
from aio_pika import connect, IncomingMessage
from beanie import init_beanie
from contextlib import asynccontextmanager
from fastapi import FastAPI
import json
import redis
from motor.motor_asyncio import AsyncIOMotorClient

from config import MONGODB_HOST, MONGODB_PORT, MONGODB_DATABASE, USES_RATE_LIMITER, RABBITMQ_REPORT_STATUS_QUEUE, \
    RABBITMQ_HOST, RABBITMQ_PORT, RABBITMQ_USERNAME, RABBITMQ_PASSWORD, REDIS_HOST, REDIS_PORT
from middlewares.rate_limiter import process_request_queue
from models.backtest import Backtest
from websocket import websocket_connection_manager


def get_redis_client():
    redis_client = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)
    yield redis_client
    redis_client.close()


async def message_callback(message: IncomingMessage):
    message_body = message.body.decode("utf-8")
    content = json.loads(message_body)
    await websocket_connection_manager.broadcast_status(content["user_id"],
                                                        {"status": "ready", "file_name": f"{content['file_name']}.csv"})


@asynccontextmanager
async def app_lifespan(_app: FastAPI):
    # Init MongoDB client
    motor_client = AsyncIOMotorClient(f"mongodb://{MONGODB_HOST}:{MONGODB_PORT}/{MONGODB_DATABASE}")
    await init_beanie(motor_client.get_default_database(), document_models=[Backtest])

    # Run background task that processes requests for rate limiter
    if USES_RATE_LIMITER:
        asyncio.create_task(process_request_queue())

    # Notify user through websocket that report is ready for download
    rabbitmq_url = f'amqp://{RABBITMQ_USERNAME}:{RABBITMQ_PASSWORD}@{RABBITMQ_HOST}:{RABBITMQ_PORT}'
    rabbitmq_connection = await connect(rabbitmq_url)
    rabbitmq_channel = await rabbitmq_connection.channel()
    rabbitmq_queue = await rabbitmq_channel.declare_queue(RABBITMQ_REPORT_STATUS_QUEUE)
    await rabbitmq_queue.consume(message_callback, no_ack=True)  # noqa

    yield
    motor_client.close()
