import json
from contextlib import contextmanager
from io import StringIO
import pandas as pd
import pika
import redis
from celery import Celery
from pymongo import MongoClient

from config import RABBITMQ_USERNAME, RABBITMQ_PASSWORD, RABBITMQ_HOST, RABBITMQ_PORT, REDIS_HOST, MONGODB_HOST, \
    MONGODB_PORT, MONGODB_DATABASE, REDIS_PORT, RABBITMQ_REPORT_STATUS_QUEUE

celery = (
    Celery("algo-trial", broker=f"amqp://{RABBITMQ_USERNAME}:{RABBITMQ_PASSWORD}@{RABBITMQ_HOST}:{RABBITMQ_PORT}",
           backend=f"redis://{REDIS_HOST}")
)

rabbitmq_credentials = pika.PlainCredentials(RABBITMQ_USERNAME, RABBITMQ_PASSWORD)
rabbitmq_parameters = pika.ConnectionParameters(host=RABBITMQ_HOST,
                                                port=RABBITMQ_PORT,
                                                credentials=rabbitmq_credentials)


def publish_rabbitmq(queue_name: str, body: dict):
    connection = pika.BlockingConnection(rabbitmq_parameters)
    channel = connection.channel()
    channel.queue_declare(queue=queue_name)
    channel.basic_publish(exchange="", routing_key=queue_name, body=json.dumps(body))
    connection.close()


@contextmanager
def get_mongodb():
    mongo_client = MongoClient(f"mongodb://{MONGODB_HOST}:{MONGODB_PORT}/")
    mongo_db = mongo_client[MONGODB_DATABASE]
    yield mongo_db
    mongo_client.close()


@contextmanager
def get_redis_client():
    redis_client = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)
    yield redis_client
    redis_client.close()


@celery.task
def generate_backtests_report(user_id: str):
    with get_mongodb() as mongo_db:
        backtests = mongo_db["backtests"].find({}, {"_id": False})
        df = pd.DataFrame(backtests)
    csv_buffer = StringIO()
    df.to_csv(csv_buffer, index=False)
    file_content = csv_buffer.getvalue()
    file_name = f"backtests_report_{user_id}"
    with get_redis_client() as redis_client:
        redis_client.set(file_name, file_content, ex=3600)  # 1 hour expiration

    publish_rabbitmq(RABBITMQ_REPORT_STATUS_QUEUE, {"user_id": user_id, "file_name": file_name})
