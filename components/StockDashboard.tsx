"use client";

import { useCallback, useEffect, useMemo, useState } from "react";

import { fetchStockAnalysis } from "@/lib/api";
import { formatCurrency, formatPercent, formatVolume } from "@/lib/formatters";
import { IndicatorBreakdown, Recommendation, StockAnalysisResponse, StockOverview, StockQuery } from "@/lib/types";
import { IndicatorCard } from "./IndicatorCard";
import { PriceChart } from "./PriceChart";
import { RecommendationCard } from "./RecommendationCard";
import { StockOverviewCard } from "./StockOverviewCard";
import { StockQueryForm } from "./StockQueryForm";

const defaultQuery: StockQuery = {
  symbol: "AAPL",
  market: "US",
  range: "6mo",
  interval: "1d",
};

export const StockDashboard = () => {
  const [query, setQuery] = useState<StockQuery>(defaultQuery);
  const [overview, setOverview] = useState<StockOverview | null>(null);
  const [indicators, setIndicators] = useState<IndicatorBreakdown | null>(null);
  const [recommendation, setRecommendation] = useState<Recommendation | null>(null);
  const [priceHistory, setPriceHistory] = useState<StockAnalysisResponse["price_history"]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const runAnalysis = useCallback(
    async (nextQuery: StockQuery) => {
      setLoading(true);
      setError(null);
      try {
        const response = await fetchStockAnalysis(nextQuery);
        setOverview(response.overview);
        setIndicators(response.indicators);
        setRecommendation(response.recommendation);
        setPriceHistory(response.price_history);
        setQuery(nextQuery);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Unexpected error");
      } finally {
        setLoading(false);
      }
    },
    []
  );

  useEffect(() => {
    void runAnalysis(defaultQuery);
  }, [runAnalysis]);

  const indicatorCards = useMemo(() => {
    if (!indicators || !overview) return [];
    const currency = overview.market === "US" ? "USD" : "INR";
    const smaValues = indicators.sma;

    return [
      {
        key: "sma",
        title: "Moving Averages",
        value: `${formatCurrency(smaValues.sma_20 ?? overview.last_price, currency)} / ${formatCurrency(
          smaValues.sma_50 ?? overview.last_price,
          currency
        )}`,
        signal: `${indicators.sma_trend.short_term} | ${indicators.sma_trend.medium_term}`,
        description: `SMA20 ${formatCurrency(smaValues.sma_20 ?? overview.last_price, currency)}, SMA50 ${formatCurrency(
          smaValues.sma_50 ?? overview.last_price,
          currency
        )}, SMA200 ${formatCurrency(smaValues.sma_200 ?? overview.last_price, currency)}`,
        badge: indicators.sma_trend.long_term,
      },
      {
        key: "rsi",
        title: "RSI",
        value: indicators.rsi.value.toFixed(1),
        signal: indicators.rsi.signal,
        description: indicators.rsi.context,
      },
      {
        key: "macd",
        title: "MACD",
        value: `${indicators.macd.macd.toFixed(2)} / ${indicators.macd.signal.toFixed(2)}`,
        signal: indicators.macd.histogram >= 0 ? "Momentum building" : "Momentum fading",
        description: `Histogram ${indicators.macd.histogram.toFixed(2)}`,
      },
      {
        key: "atr",
        title: "ATR",
        value: indicators.atr.value.toFixed(2),
        signal: indicators.atr.signal,
        description: indicators.atr.context,
      },
      {
        key: "volume",
        title: "Volume",
        value: formatVolume(indicators.volume.value),
        signal: indicators.volume.signal,
        description: indicators.volume.context,
      },
    ];
  }, [indicators, overview]);

  return (
    <div className="mx-auto flex w-full max-w-6xl flex-col gap-8 px-4 py-10">
      <header className="flex flex-col gap-3 text-center">
        <p className="text-xs font-semibold uppercase tracking-[0.4em] text-brand-400">Portfolio Ready Analytics</p>
        <h1 className="text-4xl font-bold text-white md:text-5xl">Stock Analyzer & Quant Recommendation Engine</h1>
        <p className="text-base text-slate-400 md:text-lg">
          Multi-market signal engine blending momentum, trend, volatility, and volume regimes to surface disciplined BUY / HOLD / SELL calls.
        </p>
      </header>

      <StockQueryForm initialQuery={query} onSubmit={runAnalysis} loading={loading} />

      {error ? (
        <div className="card border border-rose-500/40 bg-rose-950/60 text-rose-200">
          <h2 className="text-lg font-semibold">Unable to load analysis</h2>
          <p className="mt-2 text-sm">{error}</p>
          <p className="mt-2 text-xs uppercase tracking-wide text-rose-300/70">
            Check ticker and market selection or try again later.
          </p>
        </div>
      ) : null}

      {overview && indicators && recommendation ? (
        <>
          <StockOverviewCard overview={overview} />

          <section className="grid gap-6 md:grid-cols-2 xl:grid-cols-3">
            {indicatorCards.map((card) => (
              <IndicatorCard
                key={card.key}
                title={card.title}
                value={card.value}
                signal={card.signal}
                description={card.description}
                trendBadge={card.badge}
              />
            ))}
          </section>

          {priceHistory.length ? <PriceChart priceHistory={priceHistory} symbol={overview.symbol} /> : null}

          <RecommendationCard recommendation={recommendation} />
        </>
      ) : (
        <div className="card animate-pulse bg-slate-900/40">
          <p className="text-sm text-slate-400">Fetching quantitative signals...</p>
        </div>
      )}
    </div>
  );
};
