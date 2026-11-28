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

  const seg = (on: boolean) =>
    `cursor-pointer rounded-md px-3 py-1.5 text-sm font-medium transition-colors focus-within:ring-2 focus-within:ring-jade ${
      on ? "bg-white text-ink shadow-sm" : "text-ink-soft hover:text-ink"}`;

  return (
    <form onSubmit={submit} className="panel space-y-6" aria-labelledby="form-h">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <h2 id="form-h" className="h2">Plan a forecast</h2>
        <fieldset>
          <legend className="sr-only">Mode</legend>
          <div className="inline-flex rounded-lg bg-mist p-1" role="radiogroup">
            {(["live", "backtest"] as const).map((m) => (
              <label key={m} className={seg(mode === m)}>
                <input type="radio" className="sr-only" name="mode" checked={mode === m} onChange={() => setMode(m)} />
                {m === "live" ? "Live forecast" : "Backtest 2025"}
              </label>
            ))}
          </div>
        </fieldset>
      </div>
      <p className="-mt-3 text-sm text-ink-soft">
        {mode === "live"
          ? "Uses the latest observations and forecasts the coming days."
          : "Replays a past date and puts each prediction next to what actually happened."}
      </p>

      <div className="grid gap-6 md:grid-cols-[1.3fr_1fr]">
        <div>
          <label htmlFor="loc-search" className="label">Destination</label>
          <input
            id="loc-search"
            type="search"
            className="input"
            placeholder={`Search ${locations.length} provinces, e.g. Da Lat or Hue`}
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
          <label htmlFor="loc" className="sr-only">Select destination</label>
          <select
            id="loc"
            className="input mt-2"
            size={6}
            required
            value={location}
            onChange={(e) => setLocation(e.target.value)}
          >
            {matches.map((l) => (
              <option key={l.name} value={l.name}>{l.name} ({l.terrain}, {l.climate_zone.replace(/_/g, " ")})</option>
            ))}
          </select>
          {matches.length === 0 && <p className="mt-1 text-xs text-ink-faint">No matching province.</p>}
        </div>

        <div className="space-y-6">
          <fieldset>
            <legend className="label">Days ahead</legend>
            <div className="flex flex-wrap gap-1.5 rounded-lg bg-mist p-1" role="radiogroup">
              {model.supported_horizons.map((h) => (
                <label key={h} className={`${seg(days === h)} num min-w-9 text-center`}>
                  <input type="radio" className="sr-only" name="days" checked={days === h} onChange={() => setDays(h)} />
                  {h}
                </label>
              ))}
            </div>
            {days > 3 && <p className="mt-1.5 text-xs text-ink-faint">Days 4 to 7 are close to seasonal averages.</p>}
          </fieldset>
          {mode === "backtest" && (
            <div>
              <label htmlFor="issue" className="label">Forecast issued on</label>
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
              <p className="mt-1.5 text-xs text-ink-faint">
                {model.backtest_window.start} to {lastIssue} for a {days}-day forecast
              </p>
            </div>
          )}
          <button type="submit" className="btn w-full" disabled={loading || !location}>
            {loading ? "Forecasting..." : location ? `Forecast ${location}` : "Choose a destination"}
          </button>
        </div>
      </div>
    </form>
  );
}
