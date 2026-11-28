import type { ModelInfo } from "@/lib/api";

const REPO = "https://github.com/zaabinh/TravelChatbot-Weather";
const ORIGINAL = "https://github.com/NhanTrannn/TravelGO";

export default function Intro({ model, loading }: { model: ModelInfo | null; loading: boolean }) {
  return (
    <section aria-labelledby="intro" className="space-y-6">
      <div>
        <p className="text-sm font-medium text-sky-700">TravelGO</p>
        <h1 id="intro" className="text-3xl font-bold tracking-tight text-slate-900 sm:text-4xl">
          Weather Forecasting &amp; AI Travel Advisory
        </h1>
        <p className="mt-3 max-w-3xl text-slate-600">
          Travellers need more than a temperature: they need to know whether a destination is comfortable and safe for
          outdoor plans in the next few days. This demo forecasts daily weather for Vietnamese locations with
          machine-learning models, derives deterministic travel insights, and adds an LLM advisory with a rule-based
          fallback.
        </p>
        <p className="mt-3 max-w-3xl text-sm text-slate-600">
          Individual refactor of the weather module from the TravelGO team project. Original:{" "}
          <a className="link" href={ORIGINAL} target="_blank" rel="noreferrer">NhanTrannn/TravelGO</a>. This repository:{" "}
          <a className="link" href={REPO} target="_blank" rel="noreferrer">zaabinh/TravelChatbot-Weather</a>.
        </p>
        <div className="mt-4 max-w-3xl rounded-md border border-slate-200 bg-white p-4 text-sm text-slate-700">
          <p className="font-semibold text-slate-900">
            My role in TravelGO (2025) <span className="font-normal text-slate-500">· Machine Learning Engineer</span>
          </p>
          <ul className="mt-2 list-disc space-y-1 pl-5">
            <li>
              Developed an end-to-end weather forecasting pipeline covering 63 Vietnamese provincial-level locations,
              from API-based data collection to model training and application integration.
            </li>
            <li>Engineered temporal, lag, rolling statistical and geographical features for regional ML models.</li>
            <li>
              Integrated weather predictions into dynamic LLM prompts to generate context-aware travel recommendations
              and personalized itineraries.
            </li>
          </ul>
        </div>
      </div>

      <div className="card">
        <h2 className="text-lg font-semibold">Model &amp; dataset</h2>
        {loading || !model ? (
          <div className="mt-3 space-y-2" aria-busy="true">
            <div className="skeleton h-4 w-2/3" />
            <div className="skeleton h-4 w-1/2" />
            <div className="skeleton h-24 w-full" />
          </div>
        ) : (
          <>
            <dl className="mt-3 grid grid-cols-2 gap-3 text-sm sm:grid-cols-4">
              <Fact k="Model version" v={model.model_version} />
              <Fact k="Trained" v={model.created_at.slice(0, 10)} />
              <Fact k="Data cutoff" v={model.data_cutoff} />
              <Fact k="Horizons (days)" v={model.supported_horizons.join(", ")} />
            </dl>
            <div className="mt-4 overflow-x-auto">
              <table className="w-full text-left text-sm">
                <caption className="sr-only">Per-target model and baseline error at horizon 1</caption>
                <thead className="text-slate-500">
                  <tr>
                    <th className="py-1 pr-4 font-medium">Target</th>
                    <th className="pr-4 font-medium">Algorithm</th>
                    <th className="pr-4 font-medium">Test MAE (h=1)</th>
                    <th className="font-medium">Baseline MAE (h=1)</th>
                  </tr>
                </thead>
                <tbody>
                  {Object.entries(model.targets).map(([name, t]) => (
                    <tr key={name} className="border-t border-slate-100">
                      <td className="py-1 pr-4 font-mono">{name}</td>
                      <td className="pr-4">{t.algorithm ?? "-"}</td>
                      <td className="pr-4">{fmt(t.test_mae_h1, t.unit)}</td>
                      <td>{fmt(t.baseline_mae_h1, t.unit)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </>
        )}
      </div>
    </section>
  );
}

const fmt = (v?: number, unit?: string) => (v == null ? "-" : `${v.toFixed(2)} ${unit ?? ""}`);

function Fact({ k, v }: { k: string; v: string }) {
  return (
    <div>
      <dt className="text-slate-500">{k}</dt>
      <dd className="font-medium">{v}</dd>
    </div>
  );
}
