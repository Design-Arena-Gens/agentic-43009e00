from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query

from app.schemas import ErrorResponse, Market, StockAnalysisResponse
from services.indicators import IndicatorService
from services.market_data import MarketDataError, MarketDataService
from services.recommendations import RecommendationService


router = APIRouter(prefix="/api/v1", tags=["stocks"])


def get_market_data_service() -> MarketDataService:
    return MarketDataService()


def get_indicator_service() -> IndicatorService:
    return IndicatorService()


def get_recommendation_service() -> RecommendationService:
    return RecommendationService()


@router.get(
    "/stocks/{symbol}",
    response_model=StockAnalysisResponse,
    responses={
        404: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
    },
)
async def analyze_stock(
    symbol: str,
    market: Market = Query(Market.US, description="Target market: US, NSE, or BSE"),
    range: str = Query("6mo", description="Lookback range, e.g. 1mo, 3mo, 6mo, 1y"),
    interval: str = Query("1d", description="Sampling interval, e.g. 1d, 1h, 15m"),
    market_data: MarketDataService = Depends(get_market_data_service),
    indicators_service: IndicatorService = Depends(get_indicator_service),
    recommendation_service: RecommendationService = Depends(get_recommendation_service),
) -> StockAnalysisResponse:
    try:
        history = await market_data.fetch_price_history(symbol, market, range, interval)
    except MarketDataError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    overview = await market_data.build_overview(symbol, market, history)
    indicator_breakdown = indicators_service.calculate(history)
    recommendation = recommendation_service.generate(overview, indicator_breakdown, history)
    price_points = await market_data.build_price_points(history)

    return StockAnalysisResponse(
        overview=overview,
        indicators=indicator_breakdown,
        recommendation=recommendation,
        price_history=price_points,
    )
