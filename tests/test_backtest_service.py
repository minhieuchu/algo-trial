import pytest

from services.backtest_service import BacktestService


@pytest.mark.asyncio
async def test_run_backtest_succeed(test_db, backtest_base):
    await BacktestService.run_backtest(backtest_base)
    backtest_list = await BacktestService.get_backtests()
    assert len(backtest_list) == 1

@pytest.mark.asyncio
async def test_run_backtest_fail_time(test_db, backtest_base):
   # Start time is equal to end time
   backtest_base_1 = backtest_base.model_copy()
   backtest_base_1.end_time = backtest_base_1.start_time

   # Start time is larger than end time
   backtest_base_2 = backtest_base.model_copy()
   backtest_base_2.end_time = backtest_base_2.start_time - 50000000

   await BacktestService.run_backtest(backtest_base_1)
   await BacktestService.run_backtest(backtest_base_2)

   backtest_list = await BacktestService.get_backtests()
   assert len(backtest_list) == 0


@pytest.mark.asyncio
async def test_run_backtest_fail_ticker(test_db, backtest_base):
    # Missing ticker
    backtest_base_1 = backtest_base.model_copy()
    backtest_base_1.ticker = ""

    # Non-existent ticker
    backtest_base_2 = backtest_base.model_copy()
    backtest_base_2.ticker = "---"

    await BacktestService.run_backtest(backtest_base_1)
    await BacktestService.run_backtest(backtest_base_2)

    backtest_list = await BacktestService.get_backtests()
    assert len(backtest_list) == 0
