"use client";

import { formatCurrency, formatDateTime, formatPercent, formatVolume } from "@/lib/formatters";
import { StockOverview } from "@/lib/types";

interface StockOverviewCardProps {
  overview: StockOverview;
}

export const StockOverviewCard = ({ overview }: StockOverviewCardProps) => {
  const currency = overview.market === "US" ? "USD" : "INR";

  return (
    <section className="card flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
      <div>
        <h1 className="text-3xl font-bold text-white">{overview.symbol}</h1>
        <p className="text-sm uppercase tracking-[0.3em] text-slate-400">{overview.market} MARKET</p>
        <p className="mt-2 text-sm text-slate-400">Last updated {formatDateTime(overview.last_updated)}</p>
      </div>
      <div className="grid grid-cols-2 gap-6 text-right text-slate-300 sm:grid-cols-4">
        <div>
          <p className="text-xs uppercase tracking-wide text-slate-400">Last price</p>
          <p className="text-2xl font-semibold text-white">{formatCurrency(overview.last_price, currency)}</p>
        </div>
        <div>
          <p className="text-xs uppercase tracking-wide text-slate-400">Change</p>
          <p className={`text-2xl font-semibold ${overview.change_percent >= 0 ? "text-emerald-300" : "text-rose-300"}`}>
            {formatPercent(overview.change_percent)}
          </p>
        </div>
        <div>
          <p className="text-xs uppercase tracking-wide text-slate-400">Volume</p>
          <p className="text-2xl font-semibold text-white">{formatVolume(overview.volume)}</p>
        </div>
        <div>
          <p className="text-xs uppercase tracking-wide text-slate-400">Confidence</p>
          <p className="text-2xl font-semibold text-brand-200">Institutional grade</p>
        </div>
      </div>
    </section>
  );
};
