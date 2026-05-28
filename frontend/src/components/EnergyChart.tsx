"use client";

/**
 * EnergyChart — stacked area chart showing solar generation, grid demand,
 * and surplus (shaded) over the 24-hour simulation window.
 *
 * TODO: once API is wired, data will arrive as real TimeSlice[]. No changes
 * needed here — the component already accepts live or sample data.
 */

import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";
import { TimeSlice } from "./Dashboard";

type Props = { data: TimeSlice[] };

const fmt = (h: number) => `${String(Math.floor(h)).padStart(2, "0")}:00`;

export default function EnergyChart({ data }: Props) {
  const chartData = data
    .filter((_, i) => i % 4 === 0) // hourly ticks for readability
    .map((d) => ({
      hour: fmt(d.hour),
      Generation: d.generation_kw,
      Demand: d.demand_kw,
      Surplus: d.surplus_kw,
    }));

  return (
    <div className="bg-gray-900 rounded-xl border border-gray-800 p-4">
      <ResponsiveContainer width="100%" height={300}>
        <AreaChart data={chartData} margin={{ top: 10, right: 20, left: 0, bottom: 0 }}>
          <defs>
            <linearGradient id="genGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#facc15" stopOpacity={0.3} />
              <stop offset="95%" stopColor="#facc15" stopOpacity={0} />
            </linearGradient>
            <linearGradient id="demGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#60a5fa" stopOpacity={0.3} />
              <stop offset="95%" stopColor="#60a5fa" stopOpacity={0} />
            </linearGradient>
            <linearGradient id="surGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#4ade80" stopOpacity={0.5} />
              <stop offset="95%" stopColor="#4ade80" stopOpacity={0} />
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" stroke="#1f2937" />
          <XAxis dataKey="hour" stroke="#6b7280" tick={{ fontSize: 11 }} />
          <YAxis stroke="#6b7280" tick={{ fontSize: 11 }} unit=" kW" width={65} />
          <Tooltip
            contentStyle={{ background: "#111827", border: "1px solid #374151" }}
            labelStyle={{ color: "#d1d5db" }}
          />
          <Legend />
          <Area type="monotone" dataKey="Generation" stroke="#facc15" fill="url(#genGrad)" strokeWidth={2} />
          <Area type="monotone" dataKey="Demand"     stroke="#60a5fa" fill="url(#demGrad)" strokeWidth={2} />
          <Area type="monotone" dataKey="Surplus"    stroke="#4ade80" fill="url(#surGrad)" strokeWidth={2} />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}
