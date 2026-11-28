"use client";
import { useCallback, useEffect, useState } from "react";
import { api, API_BASE, ApiError, Loc, ModelInfo } from "./api";

type Status = "connecting" | "waking" | "ready" | "error";
const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));

/** Waits for /ready (cold-start aware, retries with backoff), then loads locations + model info. */
export function useBackend() {
  const [status, setStatus] = useState<Status>("connecting");
  const [locations, setLocations] = useState<Loc[]>([]);
  const [model, setModel] = useState<ModelInfo | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [attempt, setAttempt] = useState(0);

  const retry = useCallback(() => setAttempt((a) => a + 1), []);

  useEffect(() => {
    let cancelled = false;
    (async () => {
      setStatus("connecting");
      setError(null);
      const slow = setTimeout(() => !cancelled && setStatus("waking"), 3000);
      // Free-tier cold start: container wake-up + model loading can take ~2-3 min, so wait on /ready with a time budget.
      const deadline = Date.now() + 240_000;
      let delay = 2000;
      let lastErr = "";
      while (!cancelled && Date.now() < deadline) {
        try {
          const r = await fetch(API_BASE + "/ready");
          const j = await r.json().catch(() => ({}));
          if (r.ok) {
            const [l, m] = await Promise.all([
              api<{ locations: Loc[] }>("/api/v1/locations"),
              api<ModelInfo>("/api/v1/model"),
            ]);
            if (cancelled) return;
            clearTimeout(slow);
            setLocations(l.locations);
            setModel(m);
            setStatus("ready");
            return;
          }
          lastErr = j?.detail ? `Backend not ready: ${j.detail}` : `Backend not ready (HTTP ${r.status}).`;
          // A failure other than "still loading" (e.g. corrupt artifacts) will not fix itself.
          if (r.status === 503 && j?.detail && !String(j.detail).includes("loading")) break;
        } catch (e) {
          lastErr = e instanceof ApiError ? e.message : `Cannot reach the API at ${API_BASE}.`;
        }
        await sleep(delay);
        delay = Math.min(delay * 1.5, 10000);
      }
      clearTimeout(slow);
      if (!cancelled) {
        setError(lastErr || "Backend unavailable.");
        setStatus("error");
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [attempt]);

  return { status, locations, model, error, retry };
}
