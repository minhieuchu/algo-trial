import asyncio
from datetime import datetime
from threading import Thread
from fastapi import Request
import json
import os
import redis.asyncio as redis
from pydantic import BaseModel
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.responses import Response, JSONResponse

from config import REDIS_REQUEST_QUEUE, REDIS_PORT, REDIS_HOST


SECONDS = int(os.getenv("SECONDS", 5))
REQUEST_COUNT = int(os.getenv("REQUEST_COUNT", 2))
redis_client = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)


class UserRateLimit(BaseModel):
    start_time: int
    remaining_tokens: int


class RateLimiterMiddleware(BaseHTTPMiddleware):
    def __init__(self, app):
        super().__init__(app)

    @staticmethod
    def _get_client_id(request: Request) -> str:
        return f"{request.client.host}:{request.client.port}"

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        request_id = id(request)
        current_time = int(datetime.now().timestamp())
        await redis_client.rpush(
            REDIS_REQUEST_QUEUE,
            json.dumps(
                {
                    "id": request_id,
                    "client_id": RateLimiterMiddleware._get_client_id(request),
                    "request_time": current_time,
                }
            ),
        )

        pubsub = redis_client.pubsub()
        await pubsub.subscribe(f"response:{request_id}")

        async def check_message():
            while True:
                message = await pubsub.get_message(ignore_subscribe_messages=True)
                if message and message["type"] == "message":
                    return

        try:
            await asyncio.wait_for(check_message(), timeout=SECONDS)
            return await call_next(request)
        except asyncio.TimeoutError:
            return JSONResponse(status_code=429, content="Rate limit exceeded")


async def process_request_queue():
    async def update_rate_limit_redis(key: str, start_time: int, tokens: int):
        rate_limit = UserRateLimit(start_time=start_time, remaining_tokens=tokens)
        await redis_client.set(key, json.dumps(rate_limit.model_dump_json()))

    while True:
        _, request_scope = await redis_client.blpop(REDIS_REQUEST_QUEUE)
        parsed_request_scope = json.loads(request_scope)
        request_id = parsed_request_scope["id"]
        client_id = parsed_request_scope["client_id"]
        request_time = int(parsed_request_scope["request_time"])

        existing_rate_limit = await redis_client.get(client_id)
        delay_seconds = 0

        if existing_rate_limit is None:
            await update_rate_limit_redis(client_id, request_time, REQUEST_COUNT - 1)
        else:
            rate_limit_str = json.loads(existing_rate_limit)
            parsed_rate_limit = UserRateLimit.model_validate(json.loads(rate_limit_str))
            if request_time - parsed_rate_limit.start_time >= SECONDS:
                await update_rate_limit_redis(client_id, request_time, REQUEST_COUNT - 1)
            else:
                if parsed_rate_limit.remaining_tokens > 0:
                    await update_rate_limit_redis(
                        client_id, request_time, parsed_rate_limit.remaining_tokens - 1
                    )
                else:
                    delay_seconds = parsed_rate_limit.start_time + SECONDS - request_time
                    await update_rate_limit_redis(client_id, request_time, REQUEST_COUNT - 1)

        async def delay_execution(seconds: int):
            await asyncio.sleep(seconds)
            await redis_client.publish(f"response:{request_id}", "")

        def threaded_func():
            asyncio.run(delay_execution(delay_seconds))

        thread = Thread(target=threaded_func)
        thread.start()
