"use client";
import { useMemo, useState } from "react";
import type { ForecastRequest, Loc, ModelInfo } from "@/lib/api";

interface Props {
  locations: Loc[];
  model: ModelInfo;
  loading: boolean;
  onSubmit: (r: ForecastRequest) => void;
}

const norm = (s: string) => s.normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/đ/g, "d").toLowerCase();

export default function ForecastForm({ locations, model, loading, onSubmit }: Props) {
  const [query, setQuery] = useState("");
  const [location, setLocation] = useState("");
  const [mode, setMode] = useState<"live" | "backtest">("live");
  const [days, setDays] = useState(Math.min(3, Math.max(...model.supported_horizons)));
  const [issue, setIssue] = useState(model.backtest_window.start);
  // the backend needs observations for every forecast day: last issue date = window end - days
  const lastIssue = new Date(Date.parse(model.backtest_window.end) - days * 86_400_000).toISOString().slice(0, 10);

  const matches = useMemo(() => {
    const q = norm(query);
    return locations.filter((l) => norm(l.name).includes(q));
  }, [locations, query]);

  const submit = (e: React.FormEvent) => {
    e.preventDefault();
    if (loading || !location || (mode === "backtest" && issue > lastIssue)) return;
    onSubmit({ location, mode, days, ...(mode === "backtest" ? { issue_date: issue } : {}) });
  };

  return (
    <form onSubmit={submit} className="card space-y-4" aria-labelledby="form-h">
      <h2 id="form-h" className="text-lg font-semibold">Forecast</h2>

      <fieldset>
        <legend className="label">Mode</legend>
        <div className="inline-flex rounded-md border border-slate-300 p-0.5" role="radiogroup">
          {(["live", "backtest"] as const).map((m) => (
            <label key={m} className={`cursor-pointer rounded px-3 py-1.5 text-sm focus-within:ring-2 ${mode === m ? "bg-sky-600 text-white" : "text-slate-700"}`}>
              <input type="radio" className="sr-only" name="mode" checked={mode === m} onChange={() => setMode(m)} />
              {m === "live" ? "Live forecast" : "Historical backtest (2025)"}
            </label>
          ))}
        </div>
        <p className="mt-1 text-xs text-slate-500">
          {mode === "live"
            ? "Fetches recent observations and forecasts the coming days."
            : "Replays a past issue date; predictions are compared with what actually happened."}
        </p>
      </fieldset>

      <div className="grid gap-4 sm:grid-cols-3">
        <div className="sm:col-span-2">
          <label htmlFor="loc-search" className="label">Destination</label>
          <input
            id="loc-search"
            type="search"
            className="input"
            placeholder={`Search ${locations.length} locations...`}
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
          <label htmlFor="loc" className="sr-only">Select destination</label>
          <select
            id="loc"
            className="input mt-2"
            size={5}
            required
            value={location}
            onChange={(e) => setLocation(e.target.value)}
          >
            {matches.map((l) => (
              <option key={l.name} value={l.name}>{l.name} ({l.terrain}, {l.climate_zone})</option>
            ))}
          </select>
          {matches.length === 0 && <p className="mt-1 text-xs text-slate-500">No matching location.</p>}
        </div>

        <div className="space-y-4">
          <div>
            <label htmlFor="days" className="label">Days</label>
            <select id="days" className="input" value={days} onChange={(e) => setDays(Number(e.target.value))}>
              {model.supported_horizons.map((h) => <option key={h} value={h}>{h}</option>)}
            </select>
          </div>
          {mode === "backtest" && (
            <div>
              <label htmlFor="issue" className="label">Issue date</label>
              <input
                id="issue"
                type="date"
                className="input"
                required
                min={model.backtest_window.start}
                max={lastIssue}
                value={issue}
                onChange={(e) => setIssue(e.target.value)}
              />
              <p className="mt-1 text-xs text-slate-500">
                {model.backtest_window.start} to {lastIssue} (for {days}-day forecasts)
              </p>
            </div>
          )}
        </div>
      </div>

      <button type="submit" className="btn" disabled={loading || !location}>
        {loading ? "Generating..." : "Generate Forecast"}
      </button>
    </form>
  );
}
