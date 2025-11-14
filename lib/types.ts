export type Market = "US" | "NSE" | "BSE";

export interface IndicatorSignal {
  name: string;
  value: number;
  signal: string;
  context: string;
}

export interface TrendSnapshot {
  short_term: string;
  medium_term: string;
  long_term: string;
}

export interface MacdPayload {
  macd: number;
  signal: number;
  histogram: number;
}

export interface IndicatorBreakdown {
  sma: Record<string, number>;
  sma_trend: TrendSnapshot;
  rsi: IndicatorSignal;
  macd: MacdPayload;
  atr: IndicatorSignal;
  volume: IndicatorSignal;
}

export interface RiskNote {
  headline: string;
  details: string;
}

export interface PositionSizingHint {
  suggested_max_allocation_pct: number;
  rationale: string;
}

export type RecommendationAction = "BUY" | "HOLD" | "SELL";

export interface Recommendation {
  action: RecommendationAction;
  confidence: number;
  summary: string;
  rationale: string[];
  risk_notes: RiskNote[];
  position_sizing: PositionSizingHint;
}

export interface PricePoint {
  timestamp: string;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
}

export interface StockOverview {
  symbol: string;
  market: Market;
  last_price: number;
  change_percent: number;
  volume: number;
  last_updated: string;
}

export interface StockAnalysisResponse {
  overview: StockOverview;
  indicators: IndicatorBreakdown;
  recommendation: Recommendation;
  price_history: PricePoint[];
}

export interface StockQuery {
  symbol: string;
  market: Market;
  range: string;
  interval: string;
}
