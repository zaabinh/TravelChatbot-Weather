# TravelGO — Weather Forecasting & AI Travel Advisory

Daily weather forecasts (1–7 days) for 63 Vietnamese provinces with machine-learning models, deterministic
travel insights, and an LLM travel advisory with a rule-based fallback — served by FastAPI and shown in a
Next.js demo.

## Live demo

| | URL | Status |
|---|---|---|
| Frontend (Vercel) | https://travelchatbot-weather.vercel.app | planned — not deployed yet |
| API (Render Free) | https://travelgo-weather-api.onrender.com | planned — not deployed yet |
| API docs | https://travelgo-weather-api.onrender.com/docs | planned — not deployed yet |

The API runs on a free instance that sleeps when idle; the first request after a pause takes about 2–3 minutes
(see [cold start](#limitations)).

## Relationship to the TravelGO team project

This repository is an individual refactor of the weather-forecasting module of the team project
[NhanTrannn/TravelGO](https://github.com/NhanTrannn/TravelGO).

- **My role in the team project (2025, Machine Learning Engineer):**
  - Developed an end-to-end weather forecasting pipeline covering 63 Vietnamese provincial-level locations, from
    API-based data collection to model training and application integration.
  - Engineered temporal, lag, rolling statistical and geographical features for regional machine-learning models.
  - Integrated weather predictions into dynamic LLM prompts to generate context-aware travel recommendations and
    personalized itineraries.
- **This repository:** an audit of the module and a remediation of its ML pipeline and serving stack
  ([what changed](#what-was-fixed)).

## What was fixed

The audit found that the original evaluation could not be trusted. Details and numbers are in
[docs/MODEL_EVALUATION.md](docs/MODEL_EVALUATION.md).

| Problem in the original module | Fix |
|---|---|
| Target leakage: rolling stats included the current day and `change = t − t₋₁`, so `t = lag_1 + change` (R² = 0.9999999998) | Features use only days before the forecast date; leakage tests |
| Model selection on the test year; MAE multiplied by 100 | Chronological train / validation / test; metrics in physical units |
| Serving ignored the gap between the last observation and the requested date | Recursive forecasting from the latest observations (live) |
| Terrain flags always 0 at inference (label mismatch); off-by-one dates (UTC vs local) | One shared feature implementation for training and serving |
| Wind labelled m/s (it is daily max wind in km/h) | Units carried in the model manifest and API responses |
| 3.7 GB of per-zone RandomForest pickles, not in version control | 7 global models, 4.4 MB bundle with sha256-verified manifest |
| Module built LLM prompts but did not call or validate an LLM (Vietnamese only); obsolete docs; duplicate datasets | English demo, LLM advisory with validated output and fallback, one canonical dataset |

## Architecture

```mermaid
flowchart LR
    U[Browser] -->|HTTPS| FE[Next.js demo<br/>Vercel]
    FE -->|REST /api/v1| API[FastAPI<br/>Docker on Render]
    API -->|recent observations| OM[(Open-Meteo<br/>archive API)]
    API --> ML[weather_ml<br/>features + recursive forecast]
    ML --> B[(models/v1<br/>4.4 MB bundle)]
    API --> INS[Deterministic insights]
    INS --> LLM{LLM configured<br/>and answering?}
    LLM -->|yes| G[OpenAI-compatible<br/>chat completions]
    LLM -->|no| RB[Rule-based advisory]
```

- **Live mode:** fetches the last 31 days of observations for the location, then forecasts the next 1–7 days.
- **Backtest mode:** replays an issue date in 2025 from the packaged dataset and shows predictions next to what was
  observed, with absolute errors.
- The LLM only receives the structured forecast and the deterministic insights. Its JSON output is validated with
  Pydantic. If there is no key, a timeout, an HTTP error or invalid output, the API returns the rule-based advisory with
  `source: "rule_based"` and the reason. Forecasting never depends on the LLM.

## Machine-learning pipeline

```mermaid
flowchart LR
    D[(Open-Meteo daily data<br/>63 provinces, 2021–2025)] --> F[build_features<br/>lags, shifted rolling stats,<br/>calendar, site, climatology]
    F --> S{Chronological split}
    S -->|2021–2023| TR[Train candidates<br/>Ridge, HistGradientBoosting]
    S -->|2024| VA[Select per target]
    VA --> RF[Refit on 2021–2024]
    RF --> TE[Test once on 2025<br/>recursive 1–7 days vs baselines]
    RF --> BUNDLE[(models/v1)]
```

- **Data:** 63 locations × 1,827 days (2021-01-01 → 2026-01-01), 7 targets: mean, min and max temperature,
  humidity, rain, daily max wind (km/h) and cloud cover. No missing values.
- **Features:** 102 columns. The row for day *d* uses only observations before *d*, plus calendar, site
  information and a climatology fitted on training years only.
- **Models:** one global model per target. Ridge was selected for `temp_min`; HistGradientBoosting for the others
  (log1p target for rain).
- **Evaluation:** 359 forecast origins × 63 locations in 2025. Each multi-day forecast feeds on its own predictions,
  never on later observations. Compared with persistence, climatology and a 7-day moving average.

## Results (test year 2025)

MAE of the ML model vs the best simple baseline at each horizon. Full tables, per-zone, per-season, rainfall and
extremes analysis: [docs/MODEL_EVALUATION.md](docs/MODEL_EVALUATION.md).

| Target | Day 1: model / best baseline | Day 3: model / best baseline | Day 7: model / best baseline |
|---|---|---|---|
| temp (°C) | **0.67** / 0.79 | **1.18** / 1.25 | 1.37 / **1.26** |
| temp_min (°C) | **0.70** / 0.88 | **1.16** / 1.27 | 1.32 / **1.28** |
| temp_max (°C) | **1.13** / 1.29 | **1.64** / 1.70 | 1.79 / **1.70** |
| humidity (%) | **3.56** / 3.96 | **5.28** / 5.59 | **5.55** / 5.61 |
| rain (mm) | **4.80** / 5.84 | **5.41** / 5.83 | **5.40** / 5.84 |
| wind (km/h) | **2.83** / 3.27 | **3.37** / 3.43 | 3.48 / **3.44** |
| cloud cover (%) | **13.8** / 14.5 | 18.5 / **18.1** | 19.2 / **18.0** |

- The models beat every baseline on day 1. By day 7, climatology is better for temperature, wind and cloud cover:
  errors accumulate in the recursive forecast. The demo shows days 4–7 but they should be read as near-climatology
  guidance.
- With the original leaky features the same test gives MAE 0.000035 °C and R² = 0.9999999998, which is an arithmetic
  identity, not forecasting skill. The corrected day-1 temperature R² is 0.94.

## Technology

Python 3.13 · pandas · NumPy · scikit-learn · FastAPI · httpx · pytest · Next.js 16 · React 19 · TypeScript ·
Tailwind CSS · Docker · GitHub Actions · Render · Vercel

## Repository layout

```
weather_ml/         shared package: data loading, features, recursive forecast, artifact bundle, fast predictors
model_build/        train.py (training + evaluation), exploration and data-collection notebooks
models/v1/          released model bundle (manifest with sha256, metrics.json)
data/               canonical dataset (Open-Meteo daily data, location metadata)
api_build/app/      FastAPI service (config, schemas, forecast / insight / advisory services)
frontend/           Next.js demo
tests/              leakage, schema and fast-path equivalence tests
docs/               MODEL_EVALUATION.md and figures
```

## Quick start

Backend (from the repository root):

```bash
pip install -r api_build/requirements-dev.txt
python -m pytest tests api_build/tests -q
uvicorn api_build.app.main:app --port 8000        # http://localhost:8000/docs
```

Frontend:

```bash
cd frontend
npm ci
cp .env.example .env.local                        # NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
npm run dev                                       # http://localhost:3000
```

Both with Docker: `docker compose up --build`.

Retrain (about 48 minutes on a laptop, writes `models/v1` and `docs/figures`):

```bash
pip install -r model_build/requirements-train.txt
python model_build/train.py --out models/v1
```

## API

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Liveness (no model access) |
| GET | `/ready` | 200 once the model bundle is loaded and verified, 503 while loading or on failure |
| GET | `/api/v1/locations` | Supported locations |
| GET | `/api/v1/model` | Model version, data cutoff, horizons, backtest window, per-target test metrics |
| POST | `/api/v1/forecast` | `{location, mode: live \| backtest, days: 1–7, issue_date?}` → daily forecast + insights + timing |
| POST | `/api/v1/advisory` | Same body → forecast + travel advisory (LLM or rule-based) |

Errors use `{"error": {"code", "message"}}`. The service rate-limits per client IP, allows 2 forecasts at a time
(others wait up to 10 s), and has a 30 s request deadline.

## Deployment

**Backend on Render (free plan):** create a Blueprint from this repository (`render.yaml`, Docker runtime,
health check `/health`). Set `LLM_API_KEY` in the dashboard to enable the LLM advisory. The default provider is Google Gemini
(`gemini-flash-lite-latest` through its OpenAI-compatible endpoint; free key from Google AI Studio); any OpenAI-compatible
endpoint works by changing `LLM_BASE_URL` and `LLM_MODEL`. Without a key the advisory is rule-based.

**Frontend on Vercel:** import the repository with root directory `frontend`. `frontend/.env.production` points the
build at `https://travelgo-weather-api.onrender.com`. The API allows the origin
`https://travelchatbot-weather.vercel.app` (`ALLOWED_ORIGINS`).

**CI** (`.github/workflows/ci.yml`): Python tests (including leakage and fast-path equivalence tests), frontend
type-check, lint and build, Docker build and a smoke test (`/ready` plus a backtest forecast). Training never runs
in CI.

Resource check with Render-Free-like limits (`docker run --memory=512m --cpus=0.1`, laptop, Docker Desktop):
image 683 MB, memory 155–175 MiB, about 2 s per warm 7-day forecast, `/ready` after about 130 s. These are local
measurements, not measurements on Render.

## Limitations

- **Cold start:** at 0.1 CPU, importing pandas, scikit-learn and FastAPI takes about 2 minutes. The API opens its
  port first and the UI waits on `/ready` with a visible notice.
- **Forecast skill:** limited beyond day 2–3; no numerical weather prediction input, so typhoons, fronts and heavy
  rain are not anticipated; heavy-rain days and heat extremes are under-predicted. Point forecasts only, with no
  uncertainty estimate.
- **Data:** "observed" values are Open-Meteo reanalysis data, not station measurements; the most recent days in
  live mode may be preliminary. The deployed models are trained on 2021–2024 and evaluated on one test year (2025).

## Future work

- Blend forecasts toward climatology by horizon (weights fitted on validation) to fix days 4–7.
- Prediction intervals (quantile models) and a rain-occurrence classifier.
- Scheduled retraining that includes 2025 data, with the same chronological protocol.
- Lighter serving dependencies (export the trees, drop scikit-learn from the image) to shorten cold starts.
