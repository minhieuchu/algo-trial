import asyncio
from datetime import datetime
from fastapi import Request
import json
import redis.asyncio as redis
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.responses import Response, JSONResponse

from config import REDIS_REQUEST_QUEUE, REDIS_PORT, REDIS_HOST, RATE_LIMIT_INTERVAL_KEY, RATE_LIMIT_MAX_REQUESTS_KEY

RATE_LIMIT_MESSAGE = "rate-limited"

redis_client = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)


class RateLimiterMiddleware(BaseHTTPMiddleware):
    def __init__(self, app):
        super().__init__(app)

    @staticmethod
    def _get_client_id(request: Request) -> str:
        return f"{request.client.host}:{request.client.port}"

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        if not (request.scope["path"] == "/v1/backtests" and request.scope["method"] == "POST"):
            return await call_next(request)

        client_id = RateLimiterMiddleware._get_client_id(request)
        request_id = id(request)
        current_time = int(datetime.now().timestamp())
        await redis_client.rpush(
            REDIS_REQUEST_QUEUE,
            json.dumps(
                {
                    "id": request_id,
                    "client_id": client_id,
                    "request_time": current_time,
                }
            ),
        )

        pubsub = redis_client.pubsub()
        await pubsub.subscribe(f"response:{client_id}:{request_id}")

        async def check_message():
            while True:
                message = await pubsub.get_message(ignore_subscribe_messages=True)
                if message and message["type"] == "message":
                    if message["data"] == RATE_LIMIT_MESSAGE:
                        raise Exception(RATE_LIMIT_MESSAGE)
                    return

        try:
            rate_limit_interval = await redis_client.get(RATE_LIMIT_INTERVAL_KEY)
            await asyncio.wait_for(check_message(), timeout=int(rate_limit_interval))
            return await call_next(request)
        except Exception as e:
            print(e)
            return JSONResponse(status_code=429, content="Rate limit exceeded")


async def process_request_queue():
    while True:
        _, request_scope = await redis_client.blpop(REDIS_REQUEST_QUEUE)
        parsed_request_scope = json.loads(request_scope)
        request_id = parsed_request_scope["id"]
        client_id = parsed_request_scope["client_id"]
        request_time = int(parsed_request_scope["request_time"])

        lua_script = """
            local client_id = KEYS[1]
            local request_time = ARGV[1]
            local rate_limit_interval = ARGV[2]
            local max_requests = ARGV[3]

            redis.call('ZREMRANGEBYSCORE', client_id, '-inf', request_time - rate_limit_interval)
            local request_count = redis.call('ZCOUNT', client_id, '-inf', 'inf')
            local is_request_added = false

            if tonumber(request_count) < tonumber(max_requests) then
                redis.call('ZADD', client_id, request_time, request_time)
                is_request_added = true
            end

            return is_request_added
        """

        script = redis_client.register_script(lua_script)
        rate_limit_interval = await redis_client.get(RATE_LIMIT_INTERVAL_KEY)
        max_requests = await redis_client.get(RATE_LIMIT_MAX_REQUESTS_KEY)
        is_request_added = await script(keys=[client_id],
                                        args=[request_time, int(rate_limit_interval), int(max_requests)])

        publish_message = ""
        if not is_request_added:
            publish_message = RATE_LIMIT_MESSAGE

        await redis_client.publish(f"response:{client_id}:{request_id}", publish_message)
