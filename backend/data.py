"""
Synthetic 24-hour solar generation and grid demand curves.
Solar follows a Gaussian "duck curve"; demand follows a double-peak utility pattern.
Surplus = max(0, generation - demand) — the power GridMiner can absorb.
"""

import math
from dataclasses import dataclass
from typing import List


@dataclass
class TimeSlice:
    hour: float          # 0.0 – 23.75 in 15-min steps
    generation_kw: float # solar output
    demand_kw: float     # grid load
    surplus_kw: float    # max(0, generation - demand)


def _gaussian(x: float, mu: float, sigma: float, peak: float) -> float:
    return peak * math.exp(-0.5 * ((x - mu) / sigma) ** 2)


def generate_solar_curve(
    peak_kw: float = 500.0,
    peak_hour: float = 13.0,
    sigma_hours: float = 3.5,
    steps_per_hour: int = 4,
) -> List[float]:
    """Gaussian solar generation curve over 24 h."""
    n = 24 * steps_per_hour
    curve = []
    for i in range(n):
        hour = i / steps_per_hour
        val = _gaussian(hour, peak_hour, sigma_hours, peak_kw)
        curve.append(max(0.0, val))
    return curve


def generate_demand_curve(
    base_kw: float = 200.0,
    morning_peak_kw: float = 80.0,
    evening_peak_kw: float = 120.0,
    steps_per_hour: int = 4,
) -> List[float]:
    """
    Utility-style demand: rises in morning, dips midday (the duck belly),
    then spikes in the evening as solar drops.
    """
    n = 24 * steps_per_hour
    curve = []
    for i in range(n):
        hour = i / steps_per_hour
        morning = _gaussian(hour, 8.5, 1.5, morning_peak_kw)
        evening = _gaussian(hour, 19.0, 2.0, evening_peak_kw)
        # gentle overnight dip
        overnight = -30.0 * math.exp(-0.5 * ((hour - 3.0) / 2.0) ** 2)
        val = base_kw + morning + evening + overnight
        curve.append(max(50.0, val))
    return curve


def build_timeseries(
    peak_solar_kw: float = 500.0,
    steps_per_hour: int = 4,
) -> List[TimeSlice]:
    """Return a list of TimeSlice objects covering 24 hours."""
    generation = generate_solar_curve(peak_kw=peak_solar_kw, steps_per_hour=steps_per_hour)
    demand = generate_demand_curve(steps_per_hour=steps_per_hour)
    n = 24 * steps_per_hour
    slices = []
    for i in range(n):
        gen = generation[i]
        dem = demand[i]
        surplus = max(0.0, gen - dem)
        slices.append(TimeSlice(
            hour=round(i / steps_per_hour, 4),
            generation_kw=round(gen, 2),
            demand_kw=round(dem, 2),
            surplus_kw=round(surplus, 2),
        ))
    return slices


if __name__ == "__main__":
    ts = build_timeseries()
    for s in ts[::4]:  # print hourly
        bar = "#" * int(s.surplus_kw / 10)
        print(f"{s.hour:5.1f}h  gen={s.generation_kw:6.1f}  dem={s.demand_kw:6.1f}  surplus={s.surplus_kw:6.1f}  {bar}")
