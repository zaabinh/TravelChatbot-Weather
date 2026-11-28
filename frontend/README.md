# TravelGO Weather Demo - Frontend

Single-page Next.js 16 / React 19 / Tailwind 3 demo for the weather forecasting API: model overview, forecast form
(live or historical backtest), per-day results with chart, AI travel advisory, and an engineering transparency panel.
All numbers come from the API; nothing is hardcoded.

## Setup

```bash
npm install
cp .env.example .env.local   # set NEXT_PUBLIC_API_BASE_URL
npm run dev                  # http://localhost:3000
```

| Variable | Default | Purpose |
|----------|---------|---------|
| `NEXT_PUBLIC_API_BASE_URL` | `http://localhost:8000` | Base URL of the FastAPI backend (must allow this origin via CORS) |

## Scripts

- `npm run dev` / `npm run build` / `npm start`
- `npm run lint` - ESLint 9 flat config (`eslint-config-next`)
- `npm run typecheck` - `tsc --noEmit`

## Structure

- `app/page.tsx` - page state: backend boot, forecast, advisory
- `lib/api.ts` - typed fetch client and API types; `lib/useBackend.ts` - `/health` ping with cold-start retry, loads `/api/v1/locations` and `/api/v1/model`
- `components/` - `Intro`, `ForecastForm`, `Results` (cards, SVG chart, error table), `AdvisoryPanel`, `Transparency`
