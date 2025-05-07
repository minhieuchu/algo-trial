from datetime import datetime
from fastapi import APIRouter, BackgroundTasks
from typing import Optional
from starlette.responses import StreamingResponse

# from background_tasks import EmailSchema, send_email
from models.backtest import Backtest, BacktestBase, BacktestResponse
from security import AuthenticatedUser
from services.backtest_service import BacktestService
from tasks import generate_backtests_report
from utils import stream_redis_chunks
from websocket import websocket_connection_manager


class BacktestRouter:
    def __init__(self):
        self.route = APIRouter(prefix="/backtests", dependencies=[AuthenticatedUser])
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
            path="/report",
            endpoint=self.backtest_report,
            methods=["GET"],
        )
        self.route.add_api_route(
            path="/report/download",
            endpoint=self.backtest_download,
            methods=["GET"],
        )

    @staticmethod
    async def get_backtests() -> list[Backtest]:
        return await BacktestService.get_backtests()

    @staticmethod
    async def execute_backtest(backtest: BacktestBase, background_tasks: BackgroundTasks) -> Optional[BacktestResponse]:
        result = await BacktestService.run_backtest(backtest)
        if result:
            stock_data, backtest_result = result
            # if (backtest_result.portfolio_value >= backtest.initial_capital * 1.0
            #         or backtest_result.portfolio_value < backtest.initial_capital * 0.98):
            #     background_tasks.add_task(send_email, EmailSchema(email="minhieuchu@gmail.com"), "Sample Email")  # noqa
            return BacktestResponse(stock_data=stock_data, result=backtest_result)

        return result

    @staticmethod
    async def backtest_report(user_id: str):
        task = generate_backtests_report.delay(user_id=user_id)
        await websocket_connection_manager.broadcast_status(user_id, {"status": "pending"})
        return {"task_id": task.id}

    @staticmethod
    async def backtest_download(user_id: str):
        date_time = datetime.now().strftime("%Y-%B-%d")
        file_name = f"backtests_report_{user_id}"
        return StreamingResponse(stream_redis_chunks(user_id), media_type="text/csv", headers={
            "Content-Disposition": f"attachment; filename={file_name}_{date_time}.csv",
        })
