from fastapi import APIRouter
from typing import Optional

from models.backtest import Backtest, BacktestBase, BacktestResponse
from services.backtest_service import BacktestService
from tasks import generate_backtests_report
from websocket import connection_manager


class BacktestRouter:
    def __init__(self):
        self.route = APIRouter(prefix="/backtests")
        self.route.add_api_route(
            path="",
            endpoint=self.get_backtests,
            methods=["GET"],
            response_model=list[Backtest],
        )
        self.route.add_api_route(
            path="",
            endpoint=self.execute_backtest,
            methods=["POST"],
            response_model=Optional[BacktestResponse],
        )
        self.route.add_api_route(
            path="/report", endpoint=self.download_report, methods=["GET"]
        )

    @staticmethod
    async def get_backtests() -> list[Backtest]:
        return await BacktestService.get_backtests()

    @staticmethod
    async def execute_backtest(backtest: BacktestBase) -> Optional[BacktestResponse]:
        result = await BacktestService.run_backtest(backtest)
        if result:
            stock_data, backtest_result = result
            return BacktestResponse(stock_data=stock_data, result=backtest_result)

        return result

    @staticmethod
    async def download_report(user_id: str):
        task = generate_backtests_report.delay(user_id=user_id)
        await connection_manager.broadcast_status(user_id, {"status": "pending"})
        return {"task_id": task.id}
