"""
pytest tests for MinerController and economics module.
Run: pytest backend/tests/ -v
"""

import pytest
from backend.data import build_timeseries, TimeSlice
from backend.controller import MinerController, Miner, default_miners
from backend.economics import (
    estimate_btc_mined,
    estimate_curtailment_absorbed,
    estimate_co2_avoided,
    compute_summary,
    BITCOIN_DIFFICULTY,
)


# ── Fixtures ───────────────────────────────────────────────────────────────────

@pytest.fixture
def small_fleet():
    return [
        Miner(id="M1", hashrate_ths=100.0, power_kw=10.0),
        Miner(id="M2", hashrate_ths=50.0,  power_kw=5.0),
        Miner(id="M3", hashrate_ths=20.0,  power_kw=2.0),
    ]


@pytest.fixture
def controller(small_fleet):
    return MinerController(miners=small_fleet, surplus_threshold_kw=5.0, steps_per_hour=4)


def make_slice(hour=12.0, surplus_kw=50.0):
    gen = 300.0 + surplus_kw
    dem = 300.0
    return TimeSlice(hour=hour, generation_kw=gen, demand_kw=dem, surplus_kw=surplus_kw)


# ── Data tests ─────────────────────────────────────────────────────────────────

class TestDataGeneration:
    def test_timeseries_length(self):
        ts = build_timeseries(steps_per_hour=4)
        assert len(ts) == 96  # 24h * 4

    def test_surplus_non_negative(self):
        ts = build_timeseries()
        assert all(s.surplus_kw >= 0 for s in ts)

    def test_surplus_equals_gen_minus_demand_when_positive(self):
        ts = build_timeseries()
        for s in ts:
            expected = max(0.0, s.generation_kw - s.demand_kw)
            assert abs(s.surplus_kw - expected) < 1e-6

    def test_peak_solar_scaling(self):
        ts_low  = build_timeseries(peak_solar_kw=200.0)
        ts_high = build_timeseries(peak_solar_kw=800.0)
        max_low  = max(s.generation_kw for s in ts_low)
        max_high = max(s.generation_kw for s in ts_high)
        assert max_high > max_low

    def test_hours_are_sequential(self):
        ts = build_timeseries(steps_per_hour=4)
        for i, s in enumerate(ts):
            assert abs(s.hour - i / 4) < 1e-6


# ── Controller tests ───────────────────────────────────────────────────────────

class TestMinerController:
    def test_no_miners_below_threshold(self, controller):
        ts = make_slice(surplus_kw=3.0)  # below 5.0 threshold
        state = controller.step(ts)
        assert state.active_miners == []
        assert state.total_power_kw == 0.0

    def test_miners_activate_above_threshold(self, controller):
        ts = make_slice(surplus_kw=20.0)
        state = controller.step(ts)
        assert len(state.active_miners) > 0

    def test_power_does_not_exceed_surplus(self, controller):
        for surplus in [0, 4, 10, 15, 30, 50, 100]:
            ts = make_slice(surplus_kw=float(surplus))
            state = controller.step(ts)
            assert state.total_power_kw <= surplus + 1e-6

    def test_greedy_picks_highest_efficiency_first(self, controller):
        """M1 has 10 TH/kW, M2 has 10 TH/kW, M3 has 10 TH/kW — all equal here.
           With surplus=10: M1 (10 kW) should be the single active miner."""
        ts = make_slice(surplus_kw=10.0)
        state = controller.step(ts)
        assert "M1" in state.active_miners
        assert "M2" not in state.active_miners  # 5 kW fits but M1 fills budget

    def test_multiple_miners_fit(self, controller):
        ts = make_slice(surplus_kw=17.0)  # M1=10 + M2=5 = 15 fits; M3=2 also fits → 17
        state = controller.step(ts)
        assert set(state.active_miners) == {"M1", "M2", "M3"}

    def test_absorbed_kwh_correct(self, controller):
        ts = make_slice(surplus_kw=10.0)
        state = controller.step(ts)
        expected_kwh = state.total_power_kw * (1.0 / 4)  # 15-min slice
        assert abs(state.curtailment_absorbed_kwh - expected_kwh) < 1e-6

    def test_full_run_returns_correct_length(self, controller):
        ts = build_timeseries(steps_per_hour=4)
        states = controller.run(ts)
        assert len(states) == len(ts)

    def test_status_reflects_active(self, controller, small_fleet):
        ts = make_slice(surplus_kw=10.0)
        controller.step(ts)
        on_miners = [m for m in small_fleet if m.status == "ON"]
        assert all(m.id in ["M1"] for m in on_miners)


# ── Economics tests ────────────────────────────────────────────────────────────

class TestEconomics:
    def _run_sim(self, peak_solar_kw=500.0):
        ts = build_timeseries(peak_solar_kw=peak_solar_kw, steps_per_hour=4)
        controller = MinerController(miners=default_miners(), surplus_threshold_kw=10.0, steps_per_hour=4)
        return controller.run(ts)

    def test_btc_mined_positive_when_miners_active(self):
        states = self._run_sim()
        btc = estimate_btc_mined(states)
        # Expect some mining given 500 kW peak solar
        assert btc > 0

    def test_btc_mined_zero_when_no_surplus(self):
        ts = [make_slice(surplus_kw=0.0) for _ in range(96)]
        controller = MinerController(miners=default_miners(), surplus_threshold_kw=10.0)
        states = controller.run(ts)
        btc = estimate_btc_mined(states)
        assert btc == 0.0

    def test_curtailment_absorbed_non_negative(self):
        states = self._run_sim()
        absorbed = estimate_curtailment_absorbed(states)
        assert absorbed >= 0

    def test_co2_avoided_proportional(self):
        assert estimate_co2_avoided(1000.0, 0.44) == pytest.approx(440.0, rel=1e-6)
        assert estimate_co2_avoided(0.0) == 0.0

    def test_summary_keys(self):
        states = self._run_sim()
        summary = compute_summary(states)
        required = {"btc_mined", "btc_value_usd", "curtailment_absorbed_kwh",
                    "co2_avoided_kg", "miner_utilization_pct", "active_slices", "total_slices"}
        assert required.issubset(summary.keys())

    def test_utilization_between_0_and_100(self):
        states = self._run_sim()
        summary = compute_summary(states)
        assert 0.0 <= summary["miner_utilization_pct"] <= 100.0

    def test_more_solar_means_more_btc(self):
        states_low  = self._run_sim(peak_solar_kw=200.0)
        states_high = self._run_sim(peak_solar_kw=1000.0)
        assert estimate_btc_mined(states_high) >= estimate_btc_mined(states_low)
