from http import HTTPStatus
from starlette.testclient import TestClient
import redis

from config import REDIS_HOST, REDIS_PORT, RATE_LIMIT_INTERVAL_KEY, RATE_LIMIT_MAX_REQUESTS_KEY
from http_service import HttpService
from tests.conftest import RUN_BACKTEST_URL, backtest_base

redis_client = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)


def test_rate_limiter(test_db, backtest_base):
    redis_client.mset({RATE_LIMIT_INTERVAL_KEY: 5, RATE_LIMIT_MAX_REQUESTS_KEY: 2})
    redis_client.close()
    with TestClient(HttpService().get_app()) as test_client:
        test_client.post(RUN_BACKTEST_URL, json=backtest_base.model_dump(mode="json"))
        succeed_response = test_client.post(RUN_BACKTEST_URL, json=backtest_base.model_dump(mode="json"))
        rate_limited_response = test_client.post(RUN_BACKTEST_URL, json=backtest_base.model_dump(mode="json"))

    assert succeed_response.status_code == HTTPStatus.OK
    assert rate_limited_response.status_code == HTTPStatus.TOO_MANY_REQUESTS
