import asyncio
from contextlib import asynccontextmanager

import pika
from beanie import init_beanie
from fastapi import FastAPI
from motor.motor_asyncio import AsyncIOMotorClient

from config import MONGODB_HOST, MONGODB_PORT, MONGODB_DATABASE, USES_RATE_LIMITER, RABBITMQ_HOST, RABBITMQ_PORT, \
    RABBITMQ_REPORT_STATUS_QUEUE, RABBITMQ_USERNAME, RABBITMQ_PASSWORD
from middlewares.rate_limiter import process_request_queue
from models.backtest import Backtest
from websocket import connection_manager

parameters = pika.ConnectionParameters(host=RABBITMQ_HOST,
                                       port=RABBITMQ_PORT,
                                       credentials=pika.PlainCredentials(RABBITMQ_USERNAME, RABBITMQ_PASSWORD))

rabbitmq_connection = pika.BlockingConnection(parameters)
rabbitmq_channel = rabbitmq_connection.channel()
rabbitmq_channel.queue_declare(queue=RABBITMQ_REPORT_STATUS_QUEUE)


async def report_status_callback(ch, method, properties, body):
    user_id = body
    await connection_manager.broadcast_status(user_id, {"status": "ready"})


@asynccontextmanager
async def app_lifespan(_app: FastAPI):
    # Init MongoDB client
    motor_client = AsyncIOMotorClient(f"mongodb://{MONGODB_HOST}:{MONGODB_PORT}/{MONGODB_DATABASE}")
    await init_beanie(motor_client.get_default_database(), document_models=[Backtest])

    # Run background task that processes requests for rate limiter
    if USES_RATE_LIMITER:
        asyncio.create_task(process_request_queue())

    # Notify user through websocket that report is ready for download
    # rabbitmq_channel.basic_consume(queue=RABBITMQ_REPORT_STATUS_QUEUE, on_message_callback=report_status_callback)
    # rabbitmq_channel.start_consuming()

    yield
    motor_client.close()
