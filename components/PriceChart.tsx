"use client";

import {
  Chart as ChartJS,
  CategoryScale,
  Filler,
  Legend,
  LineElement,
  LinearScale,
  PointElement,
  TimeScale,
  Tooltip,
} from "chart.js";
import "chartjs-adapter-date-fns";
import { Line } from "react-chartjs-2";

import { PricePoint } from "@/lib/types";

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, TimeScale, Tooltip, Legend, Filler);

interface PriceChartProps {
  priceHistory: PricePoint[];
  symbol: string;
}

export const PriceChart = ({ priceHistory, symbol }: PriceChartProps) => {
  const labels = priceHistory.map((point) => new Date(point.timestamp));
  const data = {
    labels,
    datasets: [
      {
        label: `${symbol} Close`,
        data: priceHistory.map((point) => point.close),
        borderColor: "#809cff",
        backgroundColor: "rgba(128, 156, 255, 0.2)",
        tension: 0.25,
        fill: true,
        pointRadius: 0,
      },
    ],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        display: false,
      },
      tooltip: {
        intersect: false,
        mode: "index" as const,
        backgroundColor: "rgba(15, 23, 42, 0.95)",
        borderColor: "rgba(128, 156, 255, 0.4)",
        borderWidth: 1,
      },
    },
    scales: {
      x: {
        type: "time" as const,
        time: {
          unit: "day" as const,
        },
        grid: {
          color: "rgba(51, 65, 85, 0.2)",
        },
        ticks: {
          color: "rgba(203, 213, 225, 0.6)",
        },
      },
      y: {
        grid: {
          color: "rgba(51, 65, 85, 0.2)",
        },
        ticks: {
          color: "rgba(203, 213, 225, 0.6)",
        },
      },
    },
  };

  return (
    <div className="card h-96">
      <h3 className="mb-4 text-sm font-semibold uppercase tracking-wide text-slate-300">Price action</h3>
      <Line data={data} options={options} className="h-full" />
    </div>
  );
};
