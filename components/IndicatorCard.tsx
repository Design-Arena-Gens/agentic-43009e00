"use client";

import { ReactNode } from "react";
import clsx from "clsx";

interface IndicatorCardProps {
  title: string;
  value: ReactNode;
  signal?: string;
  description?: string;
  trendBadge?: string;
}

export const IndicatorCard = ({ title, value, signal, description, trendBadge }: IndicatorCardProps) => {
  const signalTone = signal?.toLowerCase() ?? "";
  const signalClass = clsx(
    "inline-flex items-center rounded-full px-3 py-1 text-xs font-semibold",
    signalTone.includes("buy") || signalTone.includes("bull") || signalTone.includes("accum")
      ? "bg-emerald-900/60 text-emerald-300 border border-emerald-700"
      : signalTone.includes("sell") || signalTone.includes("bear") || signalTone.includes("distrib")
      ? "bg-rose-900/60 text-rose-300 border border-rose-700"
      : "bg-slate-800/80 text-slate-200 border border-slate-700"
  );

  return (
    <div className="card flex flex-col gap-3">
      <div className="flex items-center justify-between gap-2">
        <h3 className="text-sm font-semibold uppercase tracking-wide text-slate-300">{title}</h3>
        {trendBadge ? (
          <span className="rounded-full border border-brand-500/40 bg-brand-500/10 px-3 py-1 text-xs font-medium text-brand-200">
            {trendBadge}
          </span>
        ) : null}
      </div>
      <div className="text-2xl font-semibold text-white">{value}</div>
      {signal ? <span className={signalClass}>{signal}</span> : null}
      {description ? <p className="text-sm text-slate-400">{description}</p> : null}
    </div>
  );
};
