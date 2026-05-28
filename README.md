# ⚡ GridMiner

**Renewable-surplus-aware Bitcoin mining controller & simulator**

GridMiner models the demand-response thesis at the heart of renewable-powered distributed computing: solar and wind farms frequently generate more electricity than the grid can absorb. Instead of curtailing (wasting) that surplus, GridMiner dynamically switches Bitcoin miners on and off as flexible load, absorbing the excess and converting it into quantified digital value (BTC mined) and environmental value (curtailment absorbed, CO₂ displaced).

This is the exact model being explored by companies like **Agile Energy X** (a TEPCO subsidiary) — combining distributed computing with renewable energy to create flexible demand that stabilises power grids while generating measurable economic returns.

---

## Architecture

```mermaid
flowchart TD
    subgraph DataLayer["Data Layer"]
        SolarCurve["☀️  Solar Generation\n(Gaussian duck curve)"]
        DemandCurve["🏙️  Grid Demand\n(double-peak utility curve)"]
        SurplusCalc["⚡ Surplus = max(0, Gen − Demand)"]
        SolarCurve --> SurplusCalc
        DemandCurve --> SurplusCalc
    end

    subgraph Controller["Demand-Response Controller"]
        Threshold["Surplus threshold check"]
        GreedyAlloc["Greedy miner allocation\n(efficiency-ranked)"]
        MinerFleet["🖥️  Miner Fleet\n(S21 / S19j / S9 mix)"]
        SurplusCalc --> Threshold
        Threshold --> GreedyAlloc
        GreedyAlloc --> MinerFleet
    end

    subgraph Economics["Economics Engine"]
        BTC["₿  BTC Mined\n(hashrate × time × difficulty)"]
        kWh["🔋 Curtailment Absorbed (kWh)"]
        CO2["🌿 CO₂ Avoided (kg)"]
        MinerFleet --> BTC
        MinerFleet --> kWh
        kWh --> CO2
    end

    subgraph API["FastAPI Backend"]
        Simulate["POST /simulate"]
        Metrics["GET /metrics"]
        Health["GET /health"]
    end

    subgraph Frontend["Next.js Dashboard"]
        KPI["KPI Cards\n(BTC · kWh · CO₂ · utilisation)"]
        EnergyChart["Area Chart\n(generation / demand / surplus)"]
        Timeline["Miner Timeline\n(ON/OFF heatmap)"]
    end

    Economics --> API
    API --> Frontend
```

---

## Tech Stack

| Layer | Technology | Purpose |
|---|---|---|
| **Backend** | Python 3.11, FastAPI | Simulation engine & REST API |
| **Data modelling** | Pure Python (math, dataclasses) | Synthetic solar/demand curves |
| **Testing** | pytest | Controller + economics unit tests |
| **Frontend** | Next.js 14, TypeScript | Dashboard shell |
| **Charts** | Recharts | Energy area chart, miner timeline |
| **Styling** | Tailwind CSS | Dark-mode UI |
| **Containerisation** | Docker, docker-compose | Service orchestration |

---

## Project Structure

```
GridMiner/
├── backend/
│   ├── data.py          # 24h solar duck curve + grid demand synthesis
│   ├── controller.py    # MinerController: greedy surplus-to-miner allocation
│   ├── economics.py     # BTC mined, curtailment absorbed, CO₂ avoided
│   ├── main.py          # FastAPI app (POST /simulate, GET /metrics)
│   ├── Dockerfile
│   ├── requirements.txt
│   └── tests/
│       └── test_controller.py   # pytest suite (data, controller, economics)
├── frontend/
│   ├── src/
│   │   ├── app/          # Next.js App Router (layout, page)
│   │   ├── components/   # Dashboard, KpiCards, EnergyChart, MinerTimeline
│   │   └── lib/          # sampleData.ts (stub for API development)
│   ├── Dockerfile
│   ├── package.json
│   ├── tailwind.config.ts
│   └── tsconfig.json
├── docker-compose.yml
├── .gitignore
├── LICENSE
└── README.md
```

---

## Core Concepts

### The Duck Curve Problem
Solar generation follows a Gaussian bell curve peaking around 13:00, while grid demand follows a double-peak pattern (morning commute + evening domestic load). The gap between peak solar and trough demand — the "belly of the duck" — creates surplus electricity that grid operators must curtail or pay to export at a loss.

### Demand-Response Mining
GridMiner's `MinerController` watches this surplus in real time (simulated at 15-minute resolution). When surplus exceeds a configurable threshold, it greedily switches on the most power-efficient miners first. When surplus drops, miners switch off. The miners act as a programmable resistive load that tracks available renewable energy rather than competing with the grid.

### Value Quantification
- **Digital value**: Each active TH/s × active time → expected BTC using the standard `reward / (difficulty × 2³²)` formula.
- **Environmental value**: Absorbed kWh × Japan grid CO₂ intensity (0.44 kg/kWh) → kg CO₂ displaced.

---

## Planned Features

### Implemented ✅
- [x] Synthetic 24h solar duck curve generator (configurable peak, sigma)
- [x] Grid demand curve with morning/evening double peak
- [x] Surplus = max(0, generation − demand) at 15-min resolution
- [x] `MinerController` greedy allocation (efficiency-ranked, power-budget-aware)
- [x] BTC mining economics (difficulty, hashrate, block reward)
- [x] Curtailment-absorbed kWh + CO₂-avoided estimator
- [x] FastAPI: `POST /simulate`, `GET /metrics`, `GET /health`
- [x] Next.js dashboard shell with KPI cards
- [x] Recharts energy area chart (generation / demand / surplus)
- [x] Miner ON/OFF timeline heatmap
- [x] Docker + docker-compose service definitions
- [x] Full pytest suite (data, controller, economics)

### Planned 🔲
- [ ] Live API wiring in Dashboard (replace sample data with real `/simulate` calls)
- [ ] Configurable simulation controls in UI (peak solar, threshold, BTC price)
- [ ] Real-time WebSocket streaming from controller during simulation
- [ ] Historical BTC price feed integration (CoinGecko API)
- [ ] Multi-day simulation with seasonal solar variation
- [ ] Miner fleet editor in UI (add/remove/configure miners)
- [ ] Export simulation results to CSV/JSON
- [ ] PostgreSQL persistence for simulation history
- [ ] Deployment: Railway (backend) + Vercel (frontend)

---

## Local Setup

### Prerequisites
- Python 3.11+
- Node.js 20+
- Docker & Docker Compose (optional)

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Run API server
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000

# Run tests
pytest backend/tests/ -v
```

The API will be live at `http://localhost:8000`.  
Interactive docs: `http://localhost:8000/docs`

**Quick smoke test:**
```bash
curl -X POST http://localhost:8000/simulate \
  -H "Content-Type: application/json" \
  -d '{"peak_solar_kw": 500, "surplus_threshold_kw": 10, "btc_price_usd": 65000}'
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Dashboard: `http://localhost:3000`

### Docker Compose (both services)

```bash
docker-compose up --build
```

- Backend: `http://localhost:8000`
- Frontend: `http://localhost:3000`

---

## API Reference

### `POST /simulate`

Run a full 24-hour demand-response simulation.

**Request body:**
```json
{
  "peak_solar_kw": 500.0,
  "surplus_threshold_kw": 10.0,
  "steps_per_hour": 4,
  "btc_price_usd": 65000.0,
  "difficulty": 88100000000000.0
}
```

**Response:** `timeseries[]` (per-slice miner states) + `summary` (aggregated economics).

### `GET /metrics`

Returns the economic/environmental summary from the most recent simulation run.

### `GET /health`

Returns `{"status": "ok"}` — used by Docker healthcheck.

---

## Motivation & Alignment with Agile Energy X

This project directly models the core mission of Agile Energy X Inc. (a TEPCO subsidiary): leveraging renewable energy surplus through distributed computing to create flexible electricity demand. By building GridMiner, the author demonstrates:

1. **Technical depth** in the domain — understanding duck curves, demand response, and distributed energy resource (DER) optimisation.
2. **Digital value creation** — quantifying BTC mined as a function of flexible mining load.
3. **Social impact orientation** — measuring environmental benefit (curtailment absorbed, CO₂ avoided) alongside economic return.
4. **Full-stack engineering** — FastAPI simulation engine backed by real physics-based models, paired with a Next.js dashboard for stakeholder communication.

---

## License

MIT © 2026 Chaitanya Kumar

---

## TODO — What's Left to Finish

- [ ] **Frontend API integration**: Replace `SAMPLE_DATA` / `SAMPLE_SUMMARY` stubs in `Dashboard.tsx` with real `fetch()` calls to `POST /simulate` and `GET /metrics`.
- [ ] **Simulation controls UI**: Add sliders/inputs for `peak_solar_kw`, `surplus_threshold_kw`, and `btc_price_usd` so users can explore scenarios without touching the API directly.
- [ ] **WebSocket streaming**: Emit controller state per time-slice over a WebSocket so the frontend can animate the simulation in real time rather than receiving a bulk response.
- [ ] **BTC price feed**: Integrate CoinGecko or Binance public API to pull live BTC/USD for realistic revenue estimates.
- [ ] **Persistence layer**: Add PostgreSQL (via SQLAlchemy or Tortoise-ORM) to store and retrieve simulation history.
- [ ] **Production Dockerfiles**: Add multi-stage builds for minimal production images (currently dev-mode only).
- [ ] **Deployment**: Backend → Railway or Fly.io; Frontend → Vercel. Set `NEXT_PUBLIC_API_URL` in environment.
- [ ] **CI**: Add GitHub Actions workflow to run `pytest` on push and `npm run build` for the frontend.
