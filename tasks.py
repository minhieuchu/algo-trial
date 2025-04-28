import json
import configparser
from contextlib import contextmanager
from io import StringIO
import pandas as pd
import pika
import redis
from celery import Celery
from pymongo import MongoClient

from config import RABBITMQ_USERNAME, RABBITMQ_PASSWORD, RABBITMQ_HOST, RABBITMQ_PORT, REDIS_HOST, MONGODB_HOST, \
    MONGODB_PORT, MONGODB_DATABASE, REDIS_PORT, RABBITMQ_REPORT_STATUS_QUEUE, RATE_LIMIT_INTERVAL_KEY, \
    RATE_LIMIT_MAX_REQUESTS_KEY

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
    fetched_backtest_count = 0
    fetch_limit = 10
    chunk_counter = 0

    while True:
        with get_mongodb() as mongo_db:
            backtests = mongo_db["backtests"].find({}, {"_id": False}).skip(fetched_backtest_count).limit(fetch_limit)
            df = pd.DataFrame(backtests)
            fetched_count = len(df)
            fetched_backtest_count += fetched_count

        if fetched_count == 0:
            break

        csv_buffer = StringIO()
        to_csv_header = False if chunk_counter > 0 else True
        df.to_csv(csv_buffer, index=False, header=to_csv_header)
        chunk_content = csv_buffer.getvalue()
        chunk_key = f"backtests_report_{user_id}_{chunk_counter}"
        with get_redis_client() as redis_client:
            redis_client.set(chunk_key, chunk_content, ex=3600)  # 1 hour expiration
        chunk_counter += 1

    publish_rabbitmq(RABBITMQ_REPORT_STATUS_QUEUE, {"user_id": user_id})


@celery.task
def read_rate_limiter_rules():
    config = configparser.ConfigParser()
    config.read("rate_limiter_rules.ini")
    interval = config["DEFAULT"]["INTERVAL"]
    max_requests = config["DEFAULT"]["MAX_REQUESTS"]
    with get_redis_client() as redis_client:
        redis_client.mset({RATE_LIMIT_INTERVAL_KEY: interval, RATE_LIMIT_MAX_REQUESTS_KEY: max_requests})


@celery.on_after_configure.connect
def setup_periodic_tasks(sender: Celery, **kwargs):
    sender.add_periodic_task(5 * 60, read_rate_limiter_rules.s(), name="Read Rate Limiter config every 5 minutes")
