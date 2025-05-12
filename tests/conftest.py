import asyncio
from datetime import timedelta
import pytest
from beanie import init_beanie
import pytest_asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from starlette.testclient import TestClient

from config import MONGODB_HOST, MONGODB_PORT, MONGODB_DATABASE_TEST
from http_service import HttpService
from models.backtest import Backtest, BacktestBase, PositionSizing
from models.strategy import Strategy, SMACrossoverParams
from repositories.user_repository import user_repository
from schemas.user import UserCreate
from security import get_hash_password, create_access_token, ACCESS_TOKEN_EXPIRE_MINUTES
from sql_db.init_db import initialize_database_tables
from sql_db.session import get_db

RUN_BACKTEST_URL = "/v1/backtests"
LIST_BACKTESTS_URL = "/v1/backtests"


@pytest.fixture(scope="session")
def test_client():
    test_client = TestClient(HttpService().get_app())
    initialize_database_tables()
    with get_db() as db:
        _, existing_user = user_repository.get_user_by_email(db, "admin@gmail.com")
        if not existing_user:
            user_create = UserCreate(name="admin", email="admin@gmail.com", password=get_hash_password("admin"))  # noqa
            user_repository.create(db, create_object=user_create)

    access_token_expire_time = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": "admin@gmail.com"}, expire_time=access_token_expire_time
    )
    test_client.headers = {"Authorization": f"Bearer {access_token}"}
    return test_client


@pytest_asyncio.fixture(scope="function")
async def test_db():
    motor_client = AsyncIOMotorClient(
        f"mongodb://{MONGODB_HOST}:{MONGODB_PORT}"
    )
    motor_client.get_io_loop = asyncio.get_event_loop
    database = motor_client[MONGODB_DATABASE_TEST]
    await init_beanie(database, document_models=[Backtest])
    yield
    await motor_client.drop_database(MONGODB_DATABASE_TEST)
    motor_client.close()


@pytest.fixture(scope="function")
def backtest_base(test_db):
    return BacktestBase(
        strategy=Strategy.SMACrossover,
        ticker="AAPL",
        start_time=1650042000,
        end_time=1725123600,
        initial_capital=100000,
        position_sizing=PositionSizing(type="percentage", value=0.1),
        strategy_params=SMACrossoverParams(fast_sma_period=10, slow_sma_period=30),
    )
