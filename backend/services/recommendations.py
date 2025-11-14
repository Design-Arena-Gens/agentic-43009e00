from __future__ import annotations

from typing import List

import numpy as np
import pandas as pd

from app.schemas import (
    IndicatorBreakdown,
    Recommendation,
    RecommendationAction,
    RiskNote,
    StockOverview,
    PositionSizingHint,
)


class RecommendationService:
    """Turn indicator state into actionable trading guidance."""

    def generate(
        self, overview: StockOverview, indicators: IndicatorBreakdown, history: pd.DataFrame
    ) -> Recommendation:
        price = overview.last_price
        score = 0
        rationale: List[str] = []

        sma20 = indicators.sma.get("sma_20")
        sma50 = indicators.sma.get("sma_50")
        sma200 = indicators.sma.get("sma_200")

        if sma20 and sma50 and sma200:
            if price > sma20 > sma50:
                score += 1
                rationale.append("Price is trading above 20 & 50 day averages, indicating supportive short-term trend.")
            elif price < sma20 < sma50:
                score -= 1
                rationale.append("Price is below key short-term averages, pointing to near-term weakness.")

            if sma50 > sma200:
                score += 1
                rationale.append("50-day average is above 200-day, confirming medium-term bullish structure.")
            elif sma50 < sma200:
                score -= 1
                rationale.append("50-day average is below 200-day, signalling medium-term softness.")

        rsi_signal = indicators.rsi.signal
        if rsi_signal == "Oversold":
            score += 1
            rationale.append("RSI indicates oversold conditions which often precede mean reversion rallies.")
        elif rsi_signal == "Overbought":
            score -= 1
            rationale.append("RSI is overbought, raising the probability of a pullback.")

        macd_hist = indicators.macd.get("histogram", 0)
        if macd_hist > 0:
            score += 1
            rationale.append("MACD histogram is positive, showing bullish momentum strength.")
        elif macd_hist < 0:
            score -= 0.5
            rationale.append("MACD momentum is fading; monitor for trend exhaustion.")

        volume_signal = indicators.volume.signal
        if volume_signal == "Accumulation":
            score += 0.5
            rationale.append("Volume expansion supports the move with healthy participation.")
        elif volume_signal == "Distribution":
            score -= 0.5
            rationale.append("Volume contraction suggests demand is weakening.")

        trend_bias = {
            "Uptrend": 0.5,
            "Downtrend": -0.5,
            "Sideways": 0,
            "Insufficient data": 0,
        }
        score += trend_bias.get(indicators.sma_trend.short_term, 0)
        score += trend_bias.get(indicators.sma_trend.medium_term, 0)
        score += 0.5 * trend_bias.get(indicators.sma_trend.long_term, 0)

        atr_pct = 0.0
        if price:
            atr_pct = indicators.atr.value / price * 100

        risk_notes = self._build_risk_notes(atr_pct, history)
        position_hint = self._position_hint(atr_pct, overview)

        action = RecommendationAction.HOLD
        if score >= 2:
            action = RecommendationAction.BUY
        elif score <= -2:
            action = RecommendationAction.SELL

        confidence = float(min(1.0, max(0.1, abs(score) / 4)))

        summary = self._summarize(action, score)

        return Recommendation(
            action=action,
            confidence=confidence,
            summary=summary,
            rationale=rationale,
            risk_notes=risk_notes,
            position_sizing=position_hint,
        )

    def _build_risk_notes(self, atr_pct: float, history: pd.DataFrame) -> List[RiskNote]:
        notes: List[RiskNote] = []
        if atr_pct >= 5:
            notes.append(
                RiskNote(
                    headline="Elevated volatility",
                    details="ATR exceeds 5% of price, expect wider swings and size positions accordingly.",
                )
            )
        elif atr_pct <= 2:
            notes.append(
                RiskNote(
                    headline="Tight trading ranges",
                    details="Low volatility regime may lead to false breakouts; consider waiting for confirmation.",
                )
            )

        if not history.empty:
            recent_low = float(history["Low"].tail(20).min())
            notes.append(
                RiskNote(
                    headline="Key risk level",
                    details=f"20-day swing low near {recent_low:.2f} remains critical support for risk management.",
                )
            )

        return notes

    def _position_hint(self, atr_pct: float, overview: StockOverview) -> PositionSizingHint:
        base_allocation = 0.2
        if atr_pct > 5:
            max_alloc = max(0.05, base_allocation * (5 / atr_pct))
            rationale = "High volatility suggests trimming exposure to keep risk contained."
        elif atr_pct < 2:
            max_alloc = min(0.35, base_allocation * (2 / max(atr_pct, 0.5)))
            rationale = "Compressed volatility allows a slightly larger starter position, but watch for breakout whipsaws."
        else:
            max_alloc = base_allocation
            rationale = "Volatility is balanced; a moderate 20% allocation suits most swing strategies."

        return PositionSizingHint(
            suggested_max_allocation_pct=float(round(max_alloc * 100, 2)),
            rationale=rationale,
        )

    def _summarize(self, action: RecommendationAction, score: float) -> str:
        action_map = {
            RecommendationAction.BUY: "Bullish setup with supportive breadth and momentum.",
            RecommendationAction.SELL: "Bearish risk skew warrants defensive stance.",
            RecommendationAction.HOLD: "Mixed signals call for patience and tighter risk controls.",
        }
        summary = action_map[action]
        summary += f" Composite score: {score:.2f}."
        return summary
