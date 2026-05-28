"""
GridMiner FastAPI backend.

Endpoints:
  POST /simulate   — run a full 24h simulation, return timeseries + summary
  GET  /metrics    — return the summary of the most recent simulation
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional

from backend.data import build_timeseries
from backend.controller import MinerController, default_miners, Miner
from backend.economics import compute_summary, BITCOIN_DIFFICULTY

app = FastAPI(
    title="GridMiner API",
    description="Renewable-surplus-aware Bitcoin mining controller simulator",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory cache of the last simulation result
_last_result: Optional[dict] = None


# ── Request / Response schemas ─────────────────────────────────────────────────

class SimulateRequest(BaseModel):
    peak_solar_kw: float = Field(500.0, ge=10, le=5000, description="Peak solar generation (kW)")
    surplus_threshold_kw: float = Field(10.0, ge=0, description="Minimum surplus before miners activate (kW)")
    steps_per_hour: int = Field(4, ge=1, le=60, description="Time steps per hour (4 = 15-min resolution)")
    btc_price_usd: float = Field(65000.0, ge=1, description="Assumed BTC price for revenue calc")
    difficulty: float = Field(BITCOIN_DIFFICULTY, ge=1, description="Bitcoin network difficulty")


class TimeSliceOut(BaseModel):
    hour: float
    generation_kw: float
    demand_kw: float
    surplus_kw: float
    active_miners: List[str]
    total_hashrate_ths: float
    total_power_kw: float
    curtailment_absorbed_kwh: float


class SimulateResponse(BaseModel):
    timeseries: List[TimeSliceOut]
    summary: dict


# ── Routes ─────────────────────────────────────────────────────────────────────

@app.post("/simulate", response_model=SimulateResponse, tags=["simulation"])
def simulate(req: SimulateRequest):
    """
    Run a 24-hour demand-response simulation.
    Returns per-slice miner states and an economic/environmental summary.
    """
    global _last_result

    timeseries = build_timeseries(
        peak_solar_kw=req.peak_solar_kw,
        steps_per_hour=req.steps_per_hour,
    )

    miners = default_miners()
    controller = MinerController(
        miners=miners,
        surplus_threshold_kw=req.surplus_threshold_kw,
        steps_per_hour=req.steps_per_hour,
    )

    states = controller.run(timeseries)

    summary = compute_summary(
        states=states,
        difficulty=req.difficulty,
        steps_per_hour=req.steps_per_hour,
        btc_price_usd=req.btc_price_usd,
    )

    combined = []
    for ts, st in zip(timeseries, states):
        combined.append(TimeSliceOut(
            hour=ts.hour,
            generation_kw=ts.generation_kw,
            demand_kw=ts.demand_kw,
            surplus_kw=ts.surplus_kw,
            active_miners=st.active_miners,
            total_hashrate_ths=st.total_hashrate_ths,
            total_power_kw=st.total_power_kw,
            curtailment_absorbed_kwh=st.curtailment_absorbed_kwh,
        ))

    _last_result = {"timeseries": [c.dict() for c in combined], "summary": summary}
    return SimulateResponse(timeseries=combined, summary=summary)


@app.get("/metrics", tags=["simulation"])
def metrics():
    """Return the summary from the most recently completed simulation."""
    if _last_result is None:
        raise HTTPException(
            status_code=404,
            detail="No simulation has been run yet. POST /simulate first.",
        )
    return _last_result["summary"]


@app.get("/health", tags=["ops"])
def health():
    return {"status": "ok"}
