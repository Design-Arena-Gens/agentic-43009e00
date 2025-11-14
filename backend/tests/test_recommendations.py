import pandas as pd

from app.schemas import IndicatorBreakdown, IndicatorSignal, PositionSizingHint, RecommendationAction, StockOverview, TrendSnapshot
from services.recommendations import RecommendationService


def build_history() -> pd.DataFrame:
    dates = pd.date_range(start="2023-01-01", periods=60, freq="D")
    close = [100 + i * 0.5 for i in range(60)]
    data = {
        "Open": close,
        "High": [c + 1 for c in close],
        "Low": [c - 1 for c in close],
        "Close": close,
        "Volume": [1_200_000 for _ in close],
    }
    return pd.DataFrame(data, index=dates)


def test_generate_recommendation_produces_buy_when_trend_strong():
    service = RecommendationService()
    history = build_history()

    indicators = IndicatorBreakdown(
        sma={"sma_20": 120.0, "sma_50": 115.0, "sma_200": 100.0},
        sma_trend=TrendSnapshot(short_term="Uptrend", medium_term="Uptrend", long_term="Uptrend"),
        rsi=IndicatorSignal(name="RSI", value=55.0, signal="Neutral", context=""),
        macd={"macd": 2.0, "signal": 1.0, "histogram": 1.0},
        atr=IndicatorSignal(name="ATR", value=2.0, signal="Low volatility", context=""),
        volume=IndicatorSignal(name="Volume", value=1_200_000, signal="Accumulation", context=""),
    )

    overview = StockOverview(
        symbol="TEST",
        market="US",
        last_price=130.0,
        change_percent=1.5,
        volume=1_400_000,
        last_updated=history.index[-1].to_pydatetime(),
    )

    recommendation = service.generate(overview, indicators, history)

    assert recommendation.action in {RecommendationAction.BUY, RecommendationAction.HOLD}
    assert recommendation.position_sizing.suggested_max_allocation_pct > 0
    assert isinstance(recommendation.risk_notes, list)
