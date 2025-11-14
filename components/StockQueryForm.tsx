"use client";

import { useEffect, useState } from "react";
import clsx from "clsx";

import { StockQuery } from "@/lib/types";

interface StockQueryFormProps {
  initialQuery: StockQuery;
  onSubmit: (query: StockQuery) => Promise<void> | void;
  loading?: boolean;
}

const marketOptions = [
  { label: "U.S. Markets", value: "US" },
  { label: "India - NSE", value: "NSE" },
  { label: "India - BSE", value: "BSE" },
];

const rangeOptions = [
  { label: "1 Month", value: "1mo" },
  { label: "3 Months", value: "3mo" },
  { label: "6 Months", value: "6mo" },
  { label: "1 Year", value: "1y" },
  { label: "2 Years", value: "2y" },
];

const intervalOptions = [
  { label: "Daily", value: "1d" },
  { label: "Hourly", value: "1h" },
  { label: "30 Minutes", value: "30m" },
  { label: "15 Minutes", value: "15m" },
];

export const StockQueryForm = ({ initialQuery, onSubmit, loading }: StockQueryFormProps) => {
  const [formState, setFormState] = useState<StockQuery>(initialQuery);

  useEffect(() => {
    setFormState(initialQuery);
  }, [initialQuery]);

  const handleChange = (key: keyof StockQuery, value: string) => {
    setFormState((prev) => ({ ...prev, [key]: value } as StockQuery));
  };

  const handleSubmit = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    await onSubmit(formState);
  };

  return (
    <form onSubmit={handleSubmit} className="card grid gap-4 lg:grid-cols-[2fr_1fr_1fr_1fr] lg:items-end">
      <label className="flex flex-col gap-2">
        <span className="text-xs uppercase tracking-wide text-slate-400">Ticker</span>
        <input
          className="rounded-xl border border-slate-700 bg-slate-900/70 px-4 py-3 text-white outline-none transition focus:border-brand-400 focus:ring-2 focus:ring-brand-500/40"
          placeholder="e.g. AAPL or RELIANCE"
          value={formState.symbol}
          onChange={(event) => handleChange("symbol", event.target.value.toUpperCase())}
          required
        />
      </label>

      <label className="flex flex-col gap-2">
        <span className="text-xs uppercase tracking-wide text-slate-400">Market</span>
        <select
          className="rounded-xl border border-slate-700 bg-slate-900/70 px-4 py-3 text-white outline-none focus:border-brand-400 focus:ring-2 focus:ring-brand-500/40"
          value={formState.market}
          onChange={(event) => handleChange("market", event.target.value)}
        >
          {marketOptions.map((option) => (
            <option key={option.value} value={option.value} className="bg-slate-900">
              {option.label}
            </option>
          ))}
        </select>
      </label>

      <label className="flex flex-col gap-2">
        <span className="text-xs uppercase tracking-wide text-slate-400">Range</span>
        <select
          className="rounded-xl border border-slate-700 bg-slate-900/70 px-4 py-3 text-white outline-none focus:border-brand-400 focus:ring-2 focus:ring-brand-500/40"
          value={formState.range}
          onChange={(event) => handleChange("range", event.target.value)}
        >
          {rangeOptions.map((option) => (
            <option key={option.value} value={option.value} className="bg-slate-900">
              {option.label}
            </option>
          ))}
        </select>
      </label>

      <label className="flex flex-col gap-2">
        <span className="text-xs uppercase tracking-wide text-slate-400">Interval</span>
        <select
          className="rounded-xl border border-slate-700 bg-slate-900/70 px-4 py-3 text-white outline-none focus:border-brand-400 focus:ring-2 focus:ring-brand-500/40"
          value={formState.interval}
          onChange={(event) => handleChange("interval", event.target.value)}
        >
          {intervalOptions.map((option) => (
            <option key={option.value} value={option.value} className="bg-slate-900">
              {option.label}
            </option>
          ))}
        </select>
      </label>

      <button
        type="submit"
        className={clsx(
          "lg:col-span-4 mt-2 inline-flex items-center justify-center gap-2 rounded-xl bg-brand-500 px-6 py-3 text-sm font-semibold uppercase tracking-wide text-white shadow-lg shadow-brand-500/30 transition hover:bg-brand-400 disabled:cursor-not-allowed disabled:bg-slate-700",
          loading && "animate-pulse"
        )}
        disabled={loading}
      >
        {loading ? "Analyzing..." : "Run Analysis"}
      </button>
    </form>
  );
};
