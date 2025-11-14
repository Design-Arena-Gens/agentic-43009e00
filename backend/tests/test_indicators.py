import pandas as pd

from services.indicators import IndicatorService


def sample_history() -> pd.DataFrame:
    dates = pd.date_range(start="2023-01-01", periods=250, freq="D")
    data = {
        "Open": [100 + i * 0.1 for i in range(250)],
        "High": [101 + i * 0.1 for i in range(250)],
        "Low": [99 + i * 0.1 for i in range(250)],
        "Close": [100 + i * 0.1 for i in range(250)],
        "Volume": [1_000_000 + ((-1) ** i) * 50_000 for i in range(250)],
    }
    df = pd.DataFrame(data, index=dates)
    return df


def test_indicator_calculation_returns_expected_fields():
    service = IndicatorService()
    history = sample_history()

    indicators = service.calculate(history)

    assert set(indicators.sma.keys()) == {"sma_20", "sma_50", "sma_200"}
    assert indicators.rsi.name == "RSI"
    assert "macd" in indicators.macd
    assert indicators.volume.name == "Volume"
    assert indicators.atr.name == "ATR"
