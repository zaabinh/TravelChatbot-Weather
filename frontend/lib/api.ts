export const API_BASE = (process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000").replace(/\/$/, "");

export type Metrics = Record<string, number>;
export interface Loc { name: string; lat: number; lon: number; terrain: string; climate_zone: string }
export interface ModelInfo {
  model_version: string;
  created_at: string;
  data_cutoff: string;
  supported_horizons: number[];
  backtest_window: { start: string; end: string };
  targets: Record<string, { algorithm?: string; unit?: string; test_mae_h1?: number; baseline_mae_h1?: number }>;
  evaluation_report_url?: string;
}
export interface Insight {
  comfort_level: string;
  travel_score: number;
  outdoor_friendly: boolean;
  positives: string[];
  risks: { severity: number; label: string }[];
}
export interface Day {
  date: string;
  horizon: number;
  predicted: Metrics;
  observed: Metrics | null;
  insight: Insight;
}
export interface Forecast {
  location: Loc;
  mode: "live" | "backtest";
  issue_date: string;
  history_source: string;
  model_version: string;
  units: Record<string, string>;
  days: Day[];
  timing_ms: Record<string, number>;
}
export interface Advisory {
  source: "llm" | "rule_based";
  llm_model: string | null;
  fallback_reason: string | null;
  suitability: "good" | "fair" | "poor";
  summary: string;
  risks: string[];
  recommended_activities: string[];
  avoid_activities: string[];
  outfit: string[];
  tips: string[];
}
export interface AdvisoryResponse { forecast: Forecast; advisory: Advisory; timing_ms: Record<string, number> }
export interface ForecastRequest { location: string; mode: "live" | "backtest"; days: number; issue_date?: string }

export class ApiError extends Error {
  constructor(public code: string, message: string) {
    super(message);
  }
}

export async function api<T>(path: string, body?: unknown, signal?: AbortSignal): Promise<T> {
  let res: Response;
  try {
    res = await fetch(API_BASE + path, {
      method: body ? "POST" : "GET",
      headers: body ? { "Content-Type": "application/json" } : undefined,
      body: body ? JSON.stringify(body) : undefined,
      signal,
    });
  } catch (e) {
    if (e instanceof DOMException && e.name === "AbortError") throw e;
    throw new ApiError("network_error", `Cannot reach the API at ${API_BASE}.`);
  }
  if (!res.ok) {
    const j = await res.json().catch(() => null);
    throw new ApiError(j?.error?.code ?? `http_${res.status}`, j?.error?.message ?? `Request failed (HTTP ${res.status}).`);
  }
  return res.json();
}
