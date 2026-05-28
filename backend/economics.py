"""
Economics module: converts hashrate + active time into BTC mined,
and absorbed kWh into curtailment and CO₂-avoided figures.
"""

from typing import List
from backend.controller import MinerState

# ── Constants ──────────────────────────────────────────────────────────────────

# Bitcoin network difficulty (approximate, May 2025)
BITCOIN_DIFFICULTY: float = 88_100_000_000_000.0

# Block subsidy (post-2024 halving)
BLOCK_REWARD_BTC: float = 3.125

# Seconds per Bitcoin block (target)
SECONDS_PER_BLOCK: float = 600.0

# Hashrate unit conversions
THS_TO_HS: float = 1e12  # 1 TH/s = 1e12 H/s

# CO₂ intensity of curtailed solar replacing grid average (kg CO₂ per kWh avoided)
# Using Japan grid average ~0.44 kg CO₂/kWh (FY2023 TEPCO disclosure)
GRID_CO2_KG_PER_KWH: float = 0.44


# ── Core calculations ──────────────────────────────────────────────────────────

def btc_per_hash(difficulty: float = BITCOIN_DIFFICULTY) -> float:
    """
    Expected BTC earned per hash attempted.
    Formula: (block_reward) / (difficulty * 2^32)
    """
    return BLOCK_REWARD_BTC / (difficulty * (2**32))


def estimate_btc_mined(
    states: List[MinerState],
    difficulty: float = BITCOIN_DIFFICULTY,
    steps_per_hour: int = 4,
) -> float:
    """
    Sum BTC earned across all time slices.
    Each slice: hashes = hashrate_ths * THS_TO_HS * slice_duration_seconds
    """
    slice_seconds = 3600.0 / steps_per_hour
    rate = btc_per_hash(difficulty)
    total_btc = 0.0
    for state in states:
        hashes = state.total_hashrate_ths * THS_TO_HS * slice_seconds
        total_btc += hashes * rate
    return total_btc


def estimate_curtailment_absorbed(states: List[MinerState]) -> float:
    """Total kWh of surplus absorbed across all slices."""
    return sum(s.curtailment_absorbed_kwh for s in states)


def estimate_co2_avoided(absorbed_kwh: float, grid_co2_kg_per_kwh: float = GRID_CO2_KG_PER_KWH) -> float:
    """
    kg of CO₂ avoided by absorbing renewable surplus instead of grid power.
    Conservative: counts only the displacement of the marginal grid kWh.
    """
    return absorbed_kwh * grid_co2_kg_per_kwh


def compute_summary(
    states: List[MinerState],
    difficulty: float = BITCOIN_DIFFICULTY,
    steps_per_hour: int = 4,
    btc_price_usd: float = 65_000.0,
    grid_co2_kg_per_kwh: float = GRID_CO2_KG_PER_KWH,
) -> dict:
    """
    Full economic + environmental summary for a completed simulation run.
    Returns a dict suitable for JSON serialization.
    """
    btc_mined = estimate_btc_mined(states, difficulty, steps_per_hour)
    absorbed_kwh = estimate_curtailment_absorbed(states)
    co2_avoided_kg = estimate_co2_avoided(absorbed_kwh, grid_co2_kg_per_kwh)

    active_slices = sum(1 for s in states if s.active_miners)
    total_slices = len(states)
    utilization_pct = 100.0 * active_slices / total_slices if total_slices else 0.0

    return {
        "btc_mined": round(btc_mined, 8),
        "btc_value_usd": round(btc_mined * btc_price_usd, 2),
        "curtailment_absorbed_kwh": round(absorbed_kwh, 2),
        "co2_avoided_kg": round(co2_avoided_kg, 2),
        "miner_utilization_pct": round(utilization_pct, 1),
        "active_slices": active_slices,
        "total_slices": total_slices,
    }
