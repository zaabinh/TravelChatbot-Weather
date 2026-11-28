import type { Advisory } from "@/lib/api";

const TONE = { good: "bg-emerald-100 text-emerald-800", fair: "bg-amber-100 text-amber-800", poor: "bg-red-100 text-red-800" };

export default function AdvisoryPanel({ a, loading, error, onRetry }: {
  a: Advisory | null; loading: boolean; error: string | null; onRetry: () => void;
}) {
  return (
    <section className="card" aria-labelledby="adv-h" aria-busy={loading}>
      <h2 id="adv-h" className="text-lg font-semibold">AI Travel Advisory</h2>
      {loading && (
        <div className="mt-3 space-y-2">
          <div className="skeleton h-4 w-3/4" /><div className="skeleton h-4 w-2/3" /><div className="skeleton h-16 w-full" />
        </div>
      )}
      {error && !loading && (
        <div role="alert" className="mt-3 text-sm text-red-700">
          Advisory unavailable: {error}{" "}
          <button className="link" onClick={onRetry}>Retry</button>
        </div>
      )}
      {a && !loading && (
        <div className="mt-3 space-y-3 text-sm">
          <div className="flex flex-wrap items-center gap-2">
            <span className={`rounded px-2 py-0.5 font-medium ${TONE[a.suitability]}`}>Suitability: {a.suitability}</span>
            <span className="rounded bg-slate-100 px-2 py-0.5 text-slate-700">
              {a.source === "llm" ? `LLM (${a.llm_model ?? "unknown model"})` : "Rule-based fallback"}
            </span>
            {a.fallback_reason && <span className="text-xs text-slate-500">Reason: {a.fallback_reason}</span>}
          </div>
          <p>{a.summary}</p>
          <div className="grid gap-4 sm:grid-cols-2">
            <List title="Risks" items={a.risks} />
            <List title="Recommended activities" items={a.recommended_activities} />
            <List title="Avoid" items={a.avoid_activities} />
            <List title="Outfit" items={a.outfit} />
            <List title="Tips" items={a.tips} />
          </div>
        </div>
      )}
    </section>
  );
}

function List({ title, items }: { title: string; items: string[] }) {
  if (!items.length) return null;
  return (
    <div>
      <h3 className="font-medium">{title}</h3>
      <ul className="list-disc pl-5 text-slate-700">{items.map((i) => <li key={i}>{i}</li>)}</ul>
    </div>
  );
}
