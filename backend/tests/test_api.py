from datetime import datetime, timezone

import pandas as pd
from fastapi.testclient import TestClient

from app.schemas import (
    IndicatorBreakdown,
    IndicatorSignal,
    Market,
    PositionSizingHint,
    Recommendation,
    RecommendationAction,
    RiskNote,
    StockAnalysisResponse,
    StockOverview,
    TrendSnapshot,
)
from app.server import create_app
from app.routers.stocks import (
    get_indicator_service,
    get_market_data_service,
    get_recommendation_service,
)
from services.indicators import IndicatorService
from services.market_data import MarketDataService
from services.recommendations import RecommendationService


def fake_history() -> pd.DataFrame:
    dates = pd.date_range(start="2023-01-01", periods=60, freq="D")
    data = {
        "Open": [100 + i for i in range(60)],
        "High": [101 + i for i in range(60)],
        "Low": [99 + i for i in range(60)],
        "Close": [100 + i for i in range(60)],
        "Volume": [1_000_000 + i * 1000 for i in range(60)],
    }
    return pd.DataFrame(data, index=dates)


class StubMarketDataService(MarketDataService):
    def __init__(self) -> None:  # type: ignore[no-untyped-def]
        super().__init__()
        self._history = fake_history()

    async def fetch_price_history(self, symbol, market, period=None, interval=None):  # type: ignore[no-untyped-def]
        return self._history

    async def build_overview(self, symbol, market, history):  # type: ignore[no-untyped-def]
        latest = history.iloc[-1]
        return StockOverview(
            symbol=symbol.upper(),
            market=Market(market),
            last_price=float(latest["Close"]),
            change_percent=1.0,
            volume=float(latest["Volume"]),
            last_updated=datetime.now(timezone.utc),
        )

    async def build_price_points(self, history):  # type: ignore[no-untyped-def]
        return []


class StubIndicatorService(IndicatorService):
    def calculate(self, history):  # type: ignore[no-untyped-def]
        return IndicatorBreakdown(
            sma={"sma_20": 120.0, "sma_50": 110.0, "sma_200": 90.0},
            sma_trend=TrendSnapshot(short_term="Uptrend", medium_term="Uptrend", long_term="Uptrend"),
            rsi=IndicatorSignal(name="RSI", value=55.0, signal="Neutral", context=""),
            macd={"macd": 1.0, "signal": 0.5, "histogram": 0.5},
            atr=IndicatorSignal(name="ATR", value=3.0, signal="Moderate volatility", context=""),
            volume=IndicatorSignal(name="Volume", value=1_000_000, signal="Normal", context=""),
        )


class StubRecommendationService(RecommendationService):
    def generate(self, overview, indicators, history):  # type: ignore[no-untyped-def]
        return Recommendation(
            action=RecommendationAction.BUY,
            confidence=0.8,
            summary="Bullish bias",
            rationale=["stub"],
            risk_notes=[RiskNote(headline="Risk", details="details")],
            position_sizing=PositionSizingHint(suggested_max_allocation_pct=20, rationale="stub"),
        )


def test_analyze_stock_returns_payload():
    app = create_app()

    app.dependency_overrides[get_market_data_service] = lambda: StubMarketDataService()
    app.dependency_overrides[get_indicator_service] = lambda: StubIndicatorService()
    app.dependency_overrides[get_recommendation_service] = lambda: StubRecommendationService()

    client = TestClient(app)

    response = client.get("/api/v1/stocks/TSLA")
    assert response.status_code == 200

    payload = StockAnalysisResponse.parse_obj(response.json())
    assert payload.overview.symbol == "TSLA"
    assert payload.recommendation.action == RecommendationAction.BUY
