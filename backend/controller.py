"""
MinerController: demand-response switching logic.

Each miner has a power draw (kW) and hashrate (TH/s).
At each time step, the controller greedily assigns miners to available surplus,
switching ON the highest-hashrate miners that fit within the surplus budget,
and switching OFF the rest.
"""

from dataclasses import dataclass, field
from typing import List, Dict
from backend.data import TimeSlice


@dataclass
class Miner:
    id: str
    hashrate_ths: float   # terahashes per second
    power_kw: float       # power draw when active
    status: str = "OFF"   # "ON" | "OFF"


@dataclass
class MinerState:
    hour: float
    surplus_kw: float
    active_miners: List[str]
    total_hashrate_ths: float
    total_power_kw: float
    curtailment_absorbed_kwh: float  # kWh absorbed this slice


class MinerController:
    def __init__(
        self,
        miners: List[Miner],
        surplus_threshold_kw: float = 10.0,
        steps_per_hour: int = 4,
    ):
        """
        miners               — list of Miner objects to manage
        surplus_threshold_kw — minimum surplus before any miner turns ON
        steps_per_hour       — time resolution of the simulation
        """
        self.miners = miners
        self.surplus_threshold_kw = surplus_threshold_kw
        self.steps_per_hour = steps_per_hour
        self._slice_hours = 1.0 / steps_per_hour

    def _allocate(self, surplus_kw: float) -> List[Miner]:
        """
        Greedy allocation: sort miners by hashrate/power efficiency descending,
        then greedily switch ON as many as the surplus budget allows.
        """
        if surplus_kw < self.surplus_threshold_kw:
            return []

        # sort by efficiency (TH/s per kW) — best value first
        ranked = sorted(self.miners, key=lambda m: m.hashrate_ths / m.power_kw, reverse=True)

        active = []
        remaining = surplus_kw
        for miner in ranked:
            if miner.power_kw <= remaining:
                active.append(miner)
                remaining -= miner.power_kw
        return active

    def step(self, ts: TimeSlice) -> MinerState:
        """Process one time slice and return the resulting miner state."""
        active = self._allocate(ts.surplus_kw)
        active_ids = {m.id for m in active}

        for miner in self.miners:
            miner.status = "ON" if miner.id in active_ids else "OFF"

        total_hashrate = sum(m.hashrate_ths for m in active)
        total_power = sum(m.power_kw for m in active)
        absorbed_kwh = total_power * self._slice_hours

        return MinerState(
            hour=ts.hour,
            surplus_kw=ts.surplus_kw,
            active_miners=sorted(active_ids),
            total_hashrate_ths=round(total_hashrate, 4),
            total_power_kw=round(total_power, 2),
            curtailment_absorbed_kwh=round(absorbed_kwh, 4),
        )

    def run(self, timeseries: List[TimeSlice]) -> List[MinerState]:
        """Run the controller over a full timeseries and return per-step states."""
        return [self.step(ts) for ts in timeseries]


def default_miners() -> List[Miner]:
    """
    Representative miner fleet: mix of older S19s and newer S21s.
    Real-world Antminer specs used as reference.
    """
    return [
        Miner(id="S21-A", hashrate_ths=200.0, power_kw=17.5),
        Miner(id="S21-B", hashrate_ths=200.0, power_kw=17.5),
        Miner(id="S19j-A", hashrate_ths=104.0, power_kw=13.0),
        Miner(id="S19j-B", hashrate_ths=104.0, power_kw=13.0),
        Miner(id="S19j-C", hashrate_ths=104.0, power_kw=13.0),
        Miner(id="S9-A",   hashrate_ths=13.5,  power_kw=1.35),
        Miner(id="S9-B",   hashrate_ths=13.5,  power_kw=1.35),
    ]
