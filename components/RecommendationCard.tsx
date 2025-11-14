"use client";

import { Recommendation } from "@/lib/types";
import clsx from "clsx";

interface RecommendationCardProps {
  recommendation: Recommendation;
}

const actionThemes = {
  BUY: {
    border: "border-emerald-500/60",
    badge: "bg-emerald-500/15 text-emerald-300 border border-emerald-500/40",
  },
  HOLD: {
    border: "border-slate-600/60",
    badge: "bg-slate-500/15 text-slate-200 border border-slate-500/40",
  },
  SELL: {
    border: "border-rose-500/60",
    badge: "bg-rose-500/15 text-rose-300 border border-rose-500/40",
  },
};

export const RecommendationCard = ({ recommendation }: RecommendationCardProps) => {
  const theme = actionThemes[recommendation.action];

  return (
    <section className={clsx("card border-2", theme.border)}>
      <header className="flex flex-col gap-2 md:flex-row md:items-center md:justify-between">
        <div className="flex items-center gap-3">
          <span className={clsx("rounded-full px-4 py-1 text-sm font-semibold", theme.badge)}>
            {recommendation.action}
          </span>
          <span className="text-sm uppercase tracking-wide text-slate-300">Confidence {(recommendation.confidence * 100).toFixed(0)}%</span>
        </div>
        <p className="text-sm text-slate-400 md:max-w-xl">{recommendation.summary}</p>
      </header>

      <div className="mt-4 grid gap-6 lg:grid-cols-2">
        <div>
          <h3 className="mb-2 text-sm font-semibold uppercase tracking-wide text-slate-300">Why this matters</h3>
          <ul className="space-y-2 text-sm text-slate-200">
            {recommendation.rationale.map((item, index) => (
              <li key={index} className="flex gap-3">
                <span className="mt-1 h-2 w-2 flex-none rounded-full bg-brand-400" />
                <span>{item}</span>
              </li>
            ))}
          </ul>
        </div>
        <div className="card bg-slate-900/80">
          <h3 className="text-sm font-semibold uppercase tracking-wide text-slate-300">Risk notes</h3>
          <ul className="mt-3 space-y-3 text-sm text-slate-300">
            {recommendation.risk_notes.map((note, index) => (
              <li key={index}>
                <p className="font-medium text-slate-200">{note.headline}</p>
                <p className="text-slate-400">{note.details}</p>
              </li>
            ))}
          </ul>
          <div className="mt-4 rounded-xl border border-brand-500/20 bg-brand-500/5 p-4 text-sm text-brand-100">
            <p className="font-semibold uppercase tracking-wide text-brand-200">Position sizing</p>
            <p className="mt-1 text-2xl font-bold text-brand-100">
              Up to {recommendation.position_sizing.suggested_max_allocation_pct}%
            </p>
            <p className="mt-2 text-brand-200">{recommendation.position_sizing.rationale}</p>
          </div>
        </div>
      </div>
    </section>
  );
};
