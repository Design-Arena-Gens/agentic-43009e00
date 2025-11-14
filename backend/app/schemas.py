from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional

from pydantic import BaseModel, Field


class Market(str, Enum):
    US = "US"
    NSE = "NSE"
    BSE = "BSE"


class IndicatorSignal(BaseModel):
    name: str
    value: float
    signal: str
    context: str


class TrendSnapshot(BaseModel):
    short_term: str
    medium_term: str
    long_term: str


class IndicatorBreakdown(BaseModel):
    sma: Dict[str, float]
    sma_trend: TrendSnapshot
    rsi: IndicatorSignal
    macd: Dict[str, float]
    atr: IndicatorSignal
    volume: IndicatorSignal


class RiskNote(BaseModel):
    headline: str
    details: str


class PositionSizingHint(BaseModel):
    suggested_max_allocation_pct: float
    rationale: str


class RecommendationAction(str, Enum):
    BUY = "BUY"
    HOLD = "HOLD"
    SELL = "SELL"


class Recommendation(BaseModel):
    action: RecommendationAction
    confidence: float = Field(..., ge=0, le=1)
    summary: str
    rationale: List[str]
    risk_notes: List[RiskNote]
    position_sizing: PositionSizingHint


class PricePoint(BaseModel):
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float


class StockOverview(BaseModel):
    symbol: str
    market: Market
    last_price: float
    change_percent: float
    volume: float
    last_updated: datetime


class StockAnalysisResponse(BaseModel):
    overview: StockOverview
    indicators: IndicatorBreakdown
    recommendation: Recommendation
    price_history: List[PricePoint]


class ErrorResponse(BaseModel):
    detail: str
    hint: Optional[str]
