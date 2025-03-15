from enum import StrEnum
from pydantic import BaseModel


class Strategy(StrEnum):
    SMACrossover = "SMACrossover"
    Momentum = "Momentum"
    Breakout = "Breakout"
    RSI = "RSI"


class SMACrossoverParams(BaseModel):
    fast_sma_period: int
    slow_sma_period: int


class MomentumParams(BaseModel):
    period: int
    threshold: float
    lookback: int


class RSIParams(BaseModel):
    rsi_period: int
    rsi_low: float
    rsi_high: float


class BreakoutParams(BaseModel):
    lookback: int
