import type { ModelInfo } from "@/lib/api";

const REPO = "https://github.com/zaabinh/TravelChatbot-Weather";
const ORIGINAL = "https://github.com/NhanTrannn/TravelGO";
const REPORT = `${REPO}/blob/main/docs/MODEL_EVALUATION.md`;

export default function Intro() {
  return (
    <header className="space-y-10">
      <nav className="flex items-center justify-between text-sm" aria-label="Project links">
        <span className="font-semibold">TravelGO weather</span>
        <div className="flex gap-5">
          <a className="text-ink-soft hover:text-ink" href={REPORT} target="_blank" rel="noreferrer">Evaluation</a>
          <a className="text-ink-soft hover:text-ink" href={REPO} target="_blank" rel="noreferrer">GitHub</a>
        </div>
      </nav>
      <div className="max-w-2xl">
        <h1 className="text-4xl font-bold leading-[1.1] tracking-tight sm:text-5xl">
          Weather for your trip in Vietnam, up to 7 days ahead
        </h1>
        <p className="mt-4 text-lg leading-relaxed text-ink-soft">
          Pick one of 63 provinces. Machine-learning models forecast temperature, rain, wind and humidity, and an AI
          advisor turns the forecast into plans, outfits and risks to watch.
        </p>
      </div>
    </header>
  );
}

export function About({ model, loading }: { model: ModelInfo | null; loading: boolean }) {
  return (
    <section aria-labelledby="about-h" className="grid grid-cols-1 gap-8 border-t border-line pt-10 lg:grid-cols-[1fr_1.4fr]">
      <div>
        <h2 id="about-h" className="h2">About this project</h2>
        <p className="mt-3 text-sm leading-relaxed text-ink-soft">
          An individual refactor of the weather module from the team project{" "}
          <a className="link" href={ORIGINAL} target="_blank" rel="noreferrer">TravelGO</a>: leak-free features,
          honest evaluation against simple baselines, and a new API and demo.{" "}
          <a className="link" href={REPO} target="_blank" rel="noreferrer">Source code</a>.
        </p>
        <h3 className="mt-6 font-semibold">
          My role in TravelGO (2025), Machine Learning Engineer
        </h3>
        <ul className="mt-2 list-disc space-y-1.5 pl-5 text-sm leading-relaxed text-ink-soft">
          <li>
            Developed an end-to-end weather forecasting pipeline covering 63 Vietnamese provincial-level locations, from
            API-based data collection to model training and application integration.
          </li>
          <li>Engineered temporal, lag, rolling statistical and geographical features for regional ML models.</li>
          <li>
            Integrated weather predictions into dynamic LLM prompts to generate context-aware travel recommendations and
            personalized itineraries.
          </li>
        </ul>
      </div>

      <div className="panel">
        <h3 className="font-semibold">Model and test results</h3>
        {loading || !model ? (
          <div className="mt-4 space-y-2" aria-busy="true">
            <div className="skeleton h-4 w-2/3" />
            <div className="skeleton h-4 w-1/2" />
            <div className="skeleton h-24 w-full" />
          </div>
        ) : (
          <>
            <dl className="mt-4 grid grid-cols-2 gap-4 text-sm sm:grid-cols-4">
              <Fact k="Version" v={model.model_version} />
              <Fact k="Trained" v={model.created_at.slice(0, 10)} />
              <Fact k="Data until" v={model.data_cutoff} />
              <Fact k="Horizon" v={`1 to ${Math.max(...model.supported_horizons)} days`} />
            </dl>
            <div className="mt-5 overflow-x-auto">
              <table className="num w-full text-left text-sm">
                <caption className="pb-2 text-left text-xs text-ink-faint">
                  Next-day error on 2025 (mean absolute error; lower is better)
                </caption>
                <thead className="text-ink-faint">
                  <tr>
                    <th className="py-1.5 pr-4 font-medium">Target</th>
                    <th className="pr-4 font-medium">Algorithm</th>
                    <th className="pr-4 text-right font-medium">Model</th>
                    <th className="text-right font-medium">Best baseline</th>
                  </tr>
                </thead>
                <tbody>
                  {Object.entries(model.targets).map(([name, t]) => (
                    <tr key={name} className="border-t border-line">
                      <td className="py-1.5 pr-4">{name.replace("_", " ")}</td>
                      <td className="pr-4 text-ink-soft">{t.algorithm ?? "-"}</td>
                      <td className="pr-4 text-right font-medium text-jade">{fmt(t.test_mae_h1, t.unit)}</td>
                      <td className="text-right text-ink-soft">{fmt(t.baseline_mae_h1, t.unit)}</td>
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
      <dt className="text-ink-faint">{k}</dt>
      <dd className="mt-0.5 font-medium">{v}</dd>
    </div>
  );
}
