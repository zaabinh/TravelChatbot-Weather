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
    <section className="card" aria-labelledby="eng-h">
      <h2 id="eng-h" className="text-lg font-semibold">Engineering transparency</h2>
      <ol className="mt-3 flex flex-wrap items-center gap-2 text-xs">
        {STAGES.map((s, i) => (
          <li key={s} className="flex items-center gap-2">
            <span className="rounded bg-slate-100 px-2 py-1">{s}</span>
            {i < STAGES.length - 1 && <span aria-hidden>&rarr;</span>}
          </li>
        ))}
      </ol>
      {rows.length > 0 ? (
        <dl className="mt-3 grid gap-x-6 gap-y-1 text-sm sm:grid-cols-2">
          {rows.map(([k, val]) => (
            <div key={k} className="flex justify-between gap-3 border-b border-slate-100 py-0.5">
              <dt className="text-slate-500">{k}</dt><dd className="text-right font-mono">{val}</dd>
            </div>
          ))}
        </dl>
      ) : (
        <p className="mt-3 text-sm text-slate-500">Generate a forecast to see run details.</p>
      )}
      <p className="mt-3 text-sm">
        <a className="link" href={REPORT} target="_blank" rel="noreferrer">Model evaluation report (docs/MODEL_EVALUATION.md)</a>
      </p>
    </section>
  );
}
