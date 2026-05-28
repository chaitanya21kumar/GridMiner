"use client";

/**
 * GridMiner Dashboard — top-level layout component.
 * Wires together KPI cards, energy chart, miner timeline, and BTC counter.
 *
 * TODO: replace SAMPLE_DATA and SAMPLE_SUMMARY with real API calls:
 *   const res = await fetch("http://localhost:8000/simulate", {
 *     method: "POST",
 *     headers: { "Content-Type": "application/json" },
 *     body: JSON.stringify({ peak_solar_kw: 500, surplus_threshold_kw: 10 }),
 *   });
 *   const data = await res.json();
 */

import { useState } from "react";
import EnergyChart from "./EnergyChart";
import MinerTimeline from "./MinerTimeline";
import KpiCards from "./KpiCards";
import SimulateButton from "./SimulateButton";
import { SAMPLE_DATA, SAMPLE_SUMMARY } from "@/lib/sampleData";

export type TimeSlice = {
  hour: number;
  generation_kw: number;
  demand_kw: number;
  surplus_kw: number;
  active_miners: string[];
  total_hashrate_ths: number;
  total_power_kw: number;
  curtailment_absorbed_kwh: number;
};

export type SimSummary = {
  btc_mined: number;
  btc_value_usd: number;
  curtailment_absorbed_kwh: number;
  co2_avoided_kg: number;
  miner_utilization_pct: number;
  active_slices: number;
  total_slices: number;
};

export default function Dashboard() {
  const [timeseries, setTimeseries] = useState<TimeSlice[]>(SAMPLE_DATA);
  const [summary, setSummary] = useState<SimSummary>(SAMPLE_SUMMARY);
  const [loading, setLoading] = useState(false);

  /**
   * TODO: wire this handler to the real /simulate endpoint.
   * For now it resets to sample data so the UI structure is demonstrable.
   */
  const handleSimulate = async () => {
    setLoading(true);
    await new Promise((r) => setTimeout(r, 800)); // simulate network latency
    setTimeseries(SAMPLE_DATA);
    setSummary(SAMPLE_SUMMARY);
    setLoading(false);
  };

  return (
    <div className="max-w-7xl mx-auto px-4 py-8 space-y-8">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-green-400">⚡ GridMiner</h1>
          <p className="text-gray-400 mt-1 text-sm">
            Renewable surplus → flexible demand → digital value
          </p>
        </div>
        <SimulateButton loading={loading} onClick={handleSimulate} />
      </div>

      {/* KPI cards */}
      <KpiCards summary={summary} />

      {/* Energy / surplus chart */}
      <section>
        <h2 className="text-lg font-semibold text-gray-200 mb-3">
          24h Generation vs. Demand &amp; Surplus
        </h2>
        <EnergyChart data={timeseries} />
      </section>

      {/* Miner on/off timeline */}
      <section>
        <h2 className="text-lg font-semibold text-gray-200 mb-3">
          Miner Activation Timeline
        </h2>
        <MinerTimeline data={timeseries} />
      </section>
    </div>
  );
}
