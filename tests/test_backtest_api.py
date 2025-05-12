from tests.conftest import RUN_BACKTEST_URL, LIST_BACKTESTS_URL


def test_run_backtest_succeed(test_db, test_client, backtest_base):
    test_client.post(RUN_BACKTEST_URL, json=backtest_base.model_dump(mode="json"))
    backtest_response = test_client.get(LIST_BACKTESTS_URL)
    backtest_list = backtest_response.json()

    assert len(backtest_list) == 1


def test_run_backtest_fail_time(test_db, test_client, backtest_base):
    # Start time is equal to end time
    backtest_base_1 = backtest_base.model_copy()
    backtest_base_1.end_time = backtest_base_1.start_time

    # Start time is larger than end time
    backtest_base_2 = backtest_base.model_copy()
    backtest_base_2.end_time = backtest_base_2.start_time - 50000000

    test_client.post(RUN_BACKTEST_URL, json=backtest_base_1.model_dump(mode="json"))
    test_client.post(RUN_BACKTEST_URL, json=backtest_base_2.model_dump(mode="json"))

    backtest_response = test_client.get(LIST_BACKTESTS_URL)
    backtest_list = backtest_response.json()

    assert len(backtest_list) == 0


def test_run_backtest_fail_ticker(test_db, test_client, backtest_base):
    # Missing ticker
    backtest_base_1 = backtest_base.model_copy()
    backtest_base_1.ticker = ""

    # Non-existent ticker
    backtest_base_2 = backtest_base.model_copy()
    backtest_base_2.ticker = "---"

    test_client.post(RUN_BACKTEST_URL, json=backtest_base_1.model_dump(mode="json"))
    test_client.post(RUN_BACKTEST_URL, json=backtest_base_2.model_dump(mode="json"))

    backtest_response = test_client.get(LIST_BACKTESTS_URL)
    backtest_list = backtest_response.json()

    assert len(backtest_list) == 0
