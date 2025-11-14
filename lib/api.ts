import { StockAnalysisResponse, StockQuery } from "./types";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "/api";

const buildUrl = ({ symbol, market, range, interval }: StockQuery) => {
  const params = new URLSearchParams({ market, range, interval });
  return `${API_BASE_URL}/v1/stocks/${encodeURIComponent(symbol) }?${params.toString()}`;
};

export async function fetchStockAnalysis(query: StockQuery): Promise<StockAnalysisResponse> {
  const endpoint = buildUrl(query);
  const response = await fetch(endpoint, {
    method: "GET",
    headers: { "Content-Type": "application/json" },
    cache: "no-store",
  });

  if (!response.ok) {
    const errorPayload = await response.json().catch(() => ({}));
    const message = errorPayload.detail ?? "Unable to fetch stock analysis.";
    throw new Error(message);
  }

  const data = (await response.json()) as StockAnalysisResponse;
  return data;
}
