from http import HTTPStatus
from starlette.testclient import TestClient

from http_service import HttpService
from tests.conftest import RUN_BACKTEST_URL, backtest_base


def test_rate_limiter(test_db, backtest_base):
    with TestClient(HttpService().get_app()) as test_client:
        test_client.post(RUN_BACKTEST_URL, json=backtest_base.model_dump(mode="json"))
        succeed_response = test_client.post(RUN_BACKTEST_URL, json=backtest_base.model_dump(mode="json"))
        rate_limited_response = test_client.post(RUN_BACKTEST_URL, json=backtest_base.model_dump(mode="json"))

    assert succeed_response.status_code == HTTPStatus.OK
    assert rate_limited_response.status_code == HTTPStatus.TOO_MANY_REQUESTS
