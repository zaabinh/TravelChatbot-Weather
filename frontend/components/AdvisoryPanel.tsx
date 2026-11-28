import type { Advisory } from "@/lib/api";

const TONE = {
  good: { bar: "bg-jade", chip: "bg-jade-tint text-jade-dark", text: "Good time to go" },
  fair: { bar: "bg-sun", chip: "bg-sun-tint text-amber-900", text: "Go with a backup plan" },
  poor: { bar: "bg-red-600", chip: "bg-red-50 text-red-800", text: "Consider other dates" },
};

export default function AdvisoryPanel({ a, loading, error, onRetry }: {
  a: Advisory | null; loading: boolean; error: string | null; onRetry: () => void;
}) {
  const tone = a ? TONE[a.suitability] : null;
  return (
    <section className="panel relative overflow-hidden" aria-labelledby="adv-h" aria-busy={loading}>
      {tone && !loading && <span aria-hidden className={`absolute inset-y-0 left-0 w-1.5 ${tone.bar}`} />}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h2 id="adv-h" className="h2">Travel advice</h2>
        {a && !loading && (
          <span className="chip bg-mist text-ink-soft">
            {a.source === "llm" ? `Written by ${a.llm_model ?? "an LLM"}` : "Rule-based fallback"}
            {a.fallback_reason && <span className="ml-1 text-ink-faint">({a.fallback_reason})</span>}
          </span>
        )}
      </div>
      {loading && (
        <div className="mt-4 space-y-2">
          <div className="skeleton h-5 w-1/3" /><div className="skeleton h-4 w-3/4" /><div className="skeleton h-20 w-full" />
        </div>
      )}
      {error && !loading && (
        <div role="alert" className="mt-4 text-sm text-red-700">
          Advice is unavailable: {error}{" "}
          <button className="link" onClick={onRetry}>Retry</button>
        </div>
      )}
      {a && tone && !loading && (
        <div className="mt-4 space-y-5">
          <div>
            <span className={`chip ${tone.chip}`}>{tone.text}</span>
            <p className="mt-3 max-w-3xl text-lg leading-relaxed">{a.summary}</p>
          </div>
          <div className="grid gap-x-8 gap-y-5 text-sm sm:grid-cols-2 lg:grid-cols-3">
            <List title="Do" items={a.recommended_activities} />
            <List title="Avoid" items={a.avoid_activities} />
            <List title="Watch out for" items={a.risks} />
            <List title="Pack" items={a.outfit} />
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
      <h3 className="font-semibold">{title}</h3>
      <ul className="mt-1.5 list-disc space-y-1 pl-5 text-ink-soft">{items.map((i) => <li key={i}>{i}</li>)}</ul>
    </div>
  );
}
