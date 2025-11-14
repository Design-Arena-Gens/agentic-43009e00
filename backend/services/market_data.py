from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

import pandas as pd
import yfinance as yf

from app.config import get_settings
from app.schemas import Market, PricePoint, StockOverview
from .cache import TTLCache


@dataclass
class MarketQuote:
    price: float
    change_percent: float
    volume: float
    last_updated: datetime


class MarketDataError(Exception):
    pass


class MarketDataService:
    """Service responsible for fetching and normalizing market data."""

    MARKET_SUFFIX = {
        Market.US: "",
        Market.NSE: ".NS",
        Market.BSE: ".BO",
    }

    def __init__(self, cache: Optional[TTLCache] = None) -> None:
        settings = get_settings()
        self._cache = cache or TTLCache(ttl_seconds=settings.cache_ttl_seconds)
        self._settings = settings

    def resolve_ticker(self, symbol: str, market: Market) -> str:
        suffix = self.MARKET_SUFFIX.get(market, "")
        cleaned = symbol.upper().replace(" ", "")
        return f"{cleaned}{suffix}"

    async def fetch_price_history(
        self,
        symbol: str,
        market: Market,
        period: Optional[str] = None,
        interval: Optional[str] = None,
    ) -> pd.DataFrame:
        period = period or self._settings.default_range
        interval = interval or self._settings.default_interval
        ticker = self.resolve_ticker(symbol, market)
        cache_key = f"history:{ticker}:{period}:{interval}"

        cached = self._cache.get(cache_key)
        if cached is not None:
            return cached.copy()

        data = await asyncio.to_thread(self._download_history, ticker, period, interval)
        if data.empty:
            raise MarketDataError("No market data available for the provided symbol.")

        trimmed = data.dropna()
        if trimmed.empty:
            raise MarketDataError("Insufficient market data for indicator calculations.")

        self._cache.set(cache_key, trimmed)
        return trimmed.copy()

    def _download_history(self, ticker: str, period: str, interval: str) -> pd.DataFrame:
        try:
            data = yf.download(ticker, period=period, interval=interval, auto_adjust=False, progress=False)
        except Exception as exc:  # pragma: no cover - network errors
            raise MarketDataError("Failed to download market data.") from exc

        if data.empty:
            return data

        data.index = pd.to_datetime(data.index)
        data.sort_index(inplace=True)
        required_columns = {"Open", "High", "Low", "Close", "Volume"}
        missing = required_columns - set(data.columns)
        if missing:
            raise MarketDataError(f"Downloaded data missing required columns: {', '.join(sorted(missing))}")
        return data

    async def build_overview(
        self,
        symbol: str,
        market: Market,
        history: pd.DataFrame,
    ) -> StockOverview:
        latest = history.iloc[-1]
        prior = history.iloc[-2] if len(history) > 1 else latest
        price = float(latest["Close"])
        prev_close = float(prior["Close"])
        change_percent = ((price - prev_close) / prev_close) * 100 if prev_close else 0
        last_updated = history.index[-1].to_pydatetime()

        return StockOverview(
            symbol=symbol.upper(),
            market=market,
            last_price=price,
            change_percent=change_percent,
            volume=float(latest["Volume"]),
            last_updated=last_updated,
        )

    async def build_price_points(self, history: pd.DataFrame) -> list[PricePoint]:
        result: list[PricePoint] = []
        for idx, row in history.iterrows():
            result.append(
                PricePoint(
                    timestamp=idx.to_pydatetime(),
                    open=float(row["Open"]),
                    high=float(row["High"]),
                    low=float(row["Low"]),
                    close=float(row["Close"]),
                    volume=float(row["Volume"]),
                )
            )
        return result
