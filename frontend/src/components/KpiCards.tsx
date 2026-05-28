"use client";

import { SimSummary } from "./Dashboard";

type Props = { summary: SimSummary };

type Card = {
  label: string;
  value: string;
  sub: string;
  color: string;
};

function buildCards(s: SimSummary): Card[] {
  return [
    {
      label: "BTC Mined",
      value: s.btc_mined.toFixed(6),
      sub: `≈ $${s.btc_value_usd.toLocaleString()}`,
      color: "text-yellow-400",
    },
    {
      label: "Curtailment Absorbed",
      value: `${s.curtailment_absorbed_kwh.toFixed(1)} kWh`,
      sub: "Renewable surplus captured",
      color: "text-green-400",
    },
    {
      label: "CO₂ Avoided",
      value: `${s.co2_avoided_kg.toFixed(1)} kg`,
      sub: "vs. grid-average electricity",
      color: "text-teal-400",
    },
    {
      label: "Miner Utilisation",
      value: `${s.miner_utilization_pct.toFixed(1)}%`,
      sub: `${s.active_slices} / ${s.total_slices} time-slices active`,
      color: "text-blue-400",
    },
  ];
}

export default function KpiCards({ summary }: Props) {
  const cards = buildCards(summary);
  return (
    <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
      {cards.map((c) => (
        <div
          key={c.label}
          className="bg-gray-900 rounded-xl border border-gray-800 p-5 flex flex-col gap-1"
        >
          <span className="text-xs uppercase tracking-widest text-gray-500">
            {c.label}
          </span>
          <span className={`text-2xl font-bold ${c.color}`}>{c.value}</span>
          <span className="text-xs text-gray-500">{c.sub}</span>
        </div>
      ))}
    </div>
  );
}
