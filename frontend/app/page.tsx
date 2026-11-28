"use client";
import { useRef, useState } from "react";
import { api, ApiError, Advisory, AdvisoryResponse, Forecast, ForecastRequest } from "@/lib/api";
import { useBackend } from "@/lib/useBackend";
import Intro, { About } from "@/components/Intro";
import ForecastForm from "@/components/ForecastForm";
import Results, { ResultsSkeleton } from "@/components/Results";
import AdvisoryPanel from "@/components/AdvisoryPanel";
import Transparency from "@/components/Transparency";

const msg = (e: unknown) => (e instanceof ApiError ? e.message : "Unexpected error.");

export default function Home() {
  const { status, locations, model, error, retry } = useBackend();
  const [loading, setLoading] = useState(false);
  const [forecast, setForecast] = useState<Forecast | null>(null);
  const [fError, setFError] = useState<string | null>(null);
  const [advisory, setAdvisory] = useState<Advisory | null>(null);
  const [advMs, setAdvMs] = useState<Record<string, number> | null>(null);
  const [aLoading, setALoading] = useState(false);
  const [aError, setAError] = useState<string | null>(null);
  const last = useRef<ForecastRequest | null>(null);

  async function loadAdvisory(req: ForecastRequest) {
    setALoading(true);
    setAError(null);
    try {
      const r = await api<AdvisoryResponse>("/api/v1/advisory", req);
      setAdvisory(r.advisory);
      setAdvMs(r.timing_ms);
    } catch (e) {
      setAError(msg(e));
    } finally {
      setALoading(false);
    }
  }

  async function generate(req: ForecastRequest) {
    if (loading) return;
    last.current = req;
    setLoading(true);
    setFError(null);
    setForecast(null);
    setAdvisory(null);
    setAdvMs(null);
    setAError(null);
    try {
      setForecast(await api<Forecast>("/api/v1/forecast", req));
    } catch (e) {
      setFError(msg(e));
      setLoading(false);
      return;
    }
    setLoading(false);
    await loadAdvisory(req);
  }

  return (
    <main className="mx-auto max-w-6xl space-y-10 px-5 py-8 sm:px-8 sm:py-10">
      <Intro />

      {(status === "connecting" || status === "waking") && (
        <div role="status" className="flex items-start gap-3 rounded-xl bg-rain-tint p-4 text-sm text-ink">
          <span aria-hidden className="mt-1.5 h-2 w-2 shrink-0 animate-pulse rounded-full bg-rain" />
          {status === "waking"
            ? "Waking up the free-tier backend and loading the models. This can take 2-3 minutes after a period of inactivity. Retrying automatically..."
            : "Connecting to the API..."}
        </div>
      )}
      {status === "error" && (
        <div role="alert" className="rounded-xl bg-red-50 p-4 text-sm text-red-800">
          Could not load the backend: {error} <button className="link" onClick={retry}>Retry</button>
        </div>
      )}

      {model && <ForecastForm locations={locations} model={model} loading={loading} onSubmit={generate} />}

      {loading && <ResultsSkeleton />}
      {fError && (
        <div role="alert" className="rounded-xl bg-red-50 p-4 text-sm text-red-800">
          Forecast failed: {fError}{" "}
          <button className="link" onClick={() => last.current && generate(last.current)}>Retry</button>
        </div>
      )}
      {forecast && <Results f={forecast} />}
      {(forecast || aLoading) && (
        <AdvisoryPanel a={advisory} loading={aLoading} error={aError} onRetry={() => last.current && loadAdvisory(last.current)} />
      )}

      <Transparency f={forecast} advisoryMs={advMs} />
      <About model={model} loading={status !== "error" && !model} />
    </main>
  );
}
