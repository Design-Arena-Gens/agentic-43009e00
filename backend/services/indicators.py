from __future__ import annotations

import numpy as np
import pandas as pd

from app.schemas import IndicatorBreakdown, IndicatorSignal, TrendSnapshot


class IndicatorComputationError(Exception):
    pass


class IndicatorService:
    """Provides quantitative indicator calculations for price history."""

    def __init__(self) -> None:
        pass

    def calculate(self, history: pd.DataFrame) -> IndicatorBreakdown:
        if history.empty:
            raise IndicatorComputationError("Cannot compute indicators on empty history.")

        close = history["Close"]
        sma_windows = [20, 50, 200]
        sma_values = {f"sma_{w}": float(close.rolling(window=w, min_periods=1).mean().iloc[-1]) for w in sma_windows}

        sma_trend = TrendSnapshot(
            short_term=self._trend_label(close, window=20),
            medium_term=self._trend_label(close, window=50),
            long_term=self._trend_label(close, window=200),
        )

        rsi_value = self._rsi(close, window=14)
        rsi_signal = self._interpret_rsi(rsi_value)

        macd_line, signal_line, histogram = self._macd(close)
        macd_payload = {
            "macd": float(macd_line),
            "signal": float(signal_line),
            "histogram": float(histogram),
        }

        atr_value = self._atr(history, window=14)
        atr_signal = self._interpret_atr(atr_value, close.iloc[-1])

        volume_signal = self._volume_signal(history)

        return IndicatorBreakdown(
            sma=sma_values,
            sma_trend=sma_trend,
            rsi=IndicatorSignal(
                name="RSI",
                value=float(rsi_value),
                signal=rsi_signal,
                context="14-period RSI helps gauge momentum extremes.",
            ),
            macd={
                "macd": macd_payload["macd"],
                "signal": macd_payload["signal"],
                "histogram": macd_payload["histogram"],
            },
            atr=IndicatorSignal(
                name="ATR",
                value=float(atr_value),
                signal=atr_signal,
                context="Average True Range indicates current volatility relative to price.",
            ),
            volume=volume_signal,
        )

    def _trend_label(self, series: pd.Series, window: int) -> str:
        if len(series) < window:
            return "Insufficient data"
        recent = series.tail(window)
        slope = recent.iloc[-1] - recent.iloc[0]
        pct = slope / recent.iloc[0] * 100 if recent.iloc[0] else 0
        if pct > 2:
            return "Uptrend"
        if pct < -2:
            return "Downtrend"
        return "Sideways"

    def _rsi(self, series: pd.Series, window: int = 14) -> float:
        delta = series.diff()
        up = delta.clip(lower=0)
        down = -delta.clip(upper=0)
        roll_up = up.rolling(window=window, min_periods=window).mean()
        roll_down = down.rolling(window=window, min_periods=window).mean()
        latest_up = roll_up.iloc[-1]
        latest_down = roll_down.iloc[-1]
        if np.isnan(latest_up) or np.isnan(latest_down):
            return 50.0
        if latest_down == 0:
            return 100.0
        rs = latest_up / latest_down
        rsi = 100 - (100 / (1 + rs))
        return float(rsi)

    def _interpret_rsi(self, rsi: float) -> str:
        if rsi >= 70:
            return "Overbought"
        if rsi <= 30:
            return "Oversold"
        return "Neutral"

    def _macd(self, series: pd.Series) -> tuple[float, float, float]:
        ema12 = series.ewm(span=12, adjust=False).mean()
        ema26 = series.ewm(span=26, adjust=False).mean()
        macd_line = ema12 - ema26
        signal_line = macd_line.ewm(span=9, adjust=False).mean()
        histogram = macd_line - signal_line
        return macd_line.iloc[-1], signal_line.iloc[-1], histogram.iloc[-1]

    def _atr(self, history: pd.DataFrame, window: int = 14) -> float:
        high = history["High"]
        low = history["Low"]
        close = history["Close"]
        prev_close = close.shift(1)
        tr = pd.concat(
            [
                high - low,
                (high - prev_close).abs(),
                (low - prev_close).abs(),
            ],
            axis=1,
        ).max(axis=1)
        atr = tr.rolling(window=window, min_periods=1).mean().iloc[-1]
        return float(atr)

    def _interpret_atr(self, atr: float, price: float) -> str:
        if price == 0:
            return "Neutral"
        pct = atr / price * 100
        if pct > 5:
            return "High volatility"
        if pct < 2:
            return "Low volatility"
        return "Moderate volatility"

    def _volume_signal(self, history: pd.DataFrame) -> IndicatorSignal:
        volume = history["Volume"]
        latest = volume.iloc[-1]
        avg20 = volume.tail(20).mean()
        change = (latest - avg20) / avg20 * 100 if avg20 else 0

        if change > 25:
            signal = "Accumulation"
            context = "Volume is significantly above the 20-day average, indicating strong interest."
        elif change < -25:
            signal = "Distribution"
            context = "Volume is sharply below the 20-day average, suggesting fading participation."
        else:
            signal = "Normal"
            context = "Volume is near its 20-day average, implying typical activity."

        return IndicatorSignal(
            name="Volume",
            value=float(latest),
            signal=signal,
            context=context,
        )
