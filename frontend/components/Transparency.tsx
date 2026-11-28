import type { Forecast } from "@/lib/api";

const STAGES = ["History fetch", "Feature engineering", "Recursive ML forecast", "Deterministic insights", "LLM advisory (with rule-based fallback)"];
const REPORT = "https://github.com/zaabinh/TravelChatbot-Weather/blob/main/docs/MODEL_EVALUATION.md";

export default function Transparency({ f, advisoryMs }: { f: Forecast | null; advisoryMs: Record<string, number> | null }) {
  const rows: [string, string][] = f
    ? [
        ["Model version", f.model_version],
        ["Issue date (last observed day)", f.issue_date],
        ["History source / freshness", f.history_source === "open-meteo-archive" ? "Open-Meteo archive (fetched live)" : "Packaged dataset (static, not live)"],
        ["Horizon", `${f.days.length} day(s)`],
        ...Object.entries(f.timing_ms).map(([k, ms]): [string, string] => [`Forecast timing: ${k}`, `${ms.toFixed(0)} ms`]),
        ...Object.entries(advisoryMs ?? {}).map(([k, ms]): [string, string] => [`Advisory timing: ${k}`, `${ms.toFixed(0)} ms`]),
      ]
    : [];
  return (
    <section className="panel" aria-labelledby="eng-h">
      <h2 id="eng-h" className="h2">How this forecast was made</h2>
      <ol className="mt-4 grid gap-2 text-sm sm:grid-cols-5">
        {STAGES.map((s, i) => (
          <li key={s} className="rounded-lg bg-mist px-3 py-2">
            <span className="num block text-xs text-ink-faint">Step {i + 1}</span>
            {s}
          </li>
        ))}
      </ol>
      {rows.length > 0 ? (
        <dl className="mt-4 grid gap-x-8 text-sm sm:grid-cols-2">
          {rows.map(([k, val]) => (
            <div key={k} className="flex justify-between gap-3 border-b border-line py-1.5">
              <dt className="text-ink-faint">{k}</dt><dd className="num text-right">{val}</dd>
            </div>
          ))}
        </dl>
      ) : (
        <p className="mt-4 text-sm text-ink-faint">Run a forecast to see its data source and timings.</p>
      )}
      <p className="mt-4 text-sm">
        <a className="link" href={REPORT} target="_blank" rel="noreferrer">Model evaluation report (docs/MODEL_EVALUATION.md)</a>
      </p>
    </section>
  );
}
