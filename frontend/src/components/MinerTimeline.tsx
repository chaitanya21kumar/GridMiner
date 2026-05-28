"use client";

/**
 * MinerTimeline — heatmap-style grid showing which miners are ON/OFF
 * at each hourly tick across the 24h simulation.
 *
 * TODO: animate transitions when simulation results refresh.
 */

import { TimeSlice } from "./Dashboard";

type Props = { data: TimeSlice[] };

const ALL_MINERS = ["S21-A", "S21-B", "S19j-A", "S19j-B", "S19j-C", "S9-A", "S9-B"];

export default function MinerTimeline({ data }: Props) {
  // Hourly sample: take every 4th slice (15-min resolution → 1h)
  const hourly = data.filter((_, i) => i % 4 === 0);

  return (
    <div className="bg-gray-900 rounded-xl border border-gray-800 p-4 overflow-x-auto">
      <table className="w-full text-xs">
        <thead>
          <tr>
            <th className="text-left text-gray-500 pr-3 pb-2 font-normal w-16">Miner</th>
            {hourly.map((d) => (
              <th
                key={d.hour}
                className="text-gray-600 font-normal pb-2 text-center"
                style={{ minWidth: 28 }}
              >
                {String(Math.floor(d.hour)).padStart(2, "0")}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {ALL_MINERS.map((miner) => (
            <tr key={miner}>
              <td className="text-gray-400 pr-3 py-1 font-mono">{miner}</td>
              {hourly.map((d) => {
                const on = d.active_miners.includes(miner);
                return (
                  <td key={d.hour} className="py-1 text-center">
                    <span
                      className={`inline-block w-5 h-5 rounded-sm ${
                        on ? "bg-green-500" : "bg-gray-800"
                      }`}
                      title={`${miner} @ ${d.hour}h: ${on ? "ON" : "OFF"}`}
                    />
                  </td>
                );
              })}
            </tr>
          ))}
        </tbody>
      </table>
      <div className="flex items-center gap-4 mt-3 text-xs text-gray-500">
        <span className="flex items-center gap-1">
          <span className="inline-block w-3 h-3 rounded-sm bg-green-500" /> ON (mining)
        </span>
        <span className="flex items-center gap-1">
          <span className="inline-block w-3 h-3 rounded-sm bg-gray-800" /> OFF (idle)
        </span>
      </div>
    </div>
  );
}
