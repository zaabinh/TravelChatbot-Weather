import type { Day, Forecast } from "@/lib/api";

const KEYS = ["temp", "temp_min", "temp_max", "humidity", "rain_sum", "wind_speed", "cloud_cover"] as const;
const LABEL: Record<string, string> = {
  temp: "Temp (mean)", temp_min: "Min", temp_max: "Max", humidity: "Humidity",
  rain_sum: "Rain", wind_speed: "Wind (max)", cloud_cover: "Cloud cover",
};

const v = (x: number | undefined, unit?: string) => (x == null ? "-" : `${x.toFixed(1)} ${unit ?? ""}`);

export function ResultsSkeleton() {
  return (
    <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3" aria-busy="true" aria-label="Loading forecast">
      {[0, 1, 2].map((i) => <div key={i} className="skeleton h-56" />)}
    </div>
  );
}

export default function Results({ f }: { f: Forecast }) {
  const backtest = f.mode === "backtest";
  return (
    <section aria-labelledby="res-h" className="space-y-4">
      <h2 id="res-h" className="text-lg font-semibold">
        {f.location.name} &middot; {backtest ? "Historical backtest" : "Live forecast"}
      </h2>
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {f.days.map((d) => <DayCard key={d.date} d={d} units={f.units} />)}
      </div>
      <Chart days={f.days} units={f.units} />
      {backtest && <ErrorTable days={f.days} units={f.units} />}
    </section>
  );
}

function DayCard({ d, units }: { d: Day; units: Record<string, string> }) {
  return (
    <article className="card">
      <header className="flex items-baseline justify-between">
        <h3 className="font-semibold">{d.date}</h3>
        <span className="text-xs text-slate-500">+{d.horizon}d &middot; score {d.insight.travel_score}/100</span>
      </header>
      <table className="mt-2 w-full text-sm">
        <thead>
          <tr className="text-left text-xs text-slate-500">
            <th className="font-medium"><span className="sr-only">Metric</span></th>
            <th className="font-medium">ML forecast</th>
            {d.observed && <th className="font-medium">Observed (Open-Meteo archive)</th>}
          </tr>
        </thead>
        <tbody>
          {KEYS.map((k) => (
            <tr key={k} className="border-t border-slate-100">
              <td className="py-0.5 text-slate-600">{LABEL[k]}</td>
              <td>{v(d.predicted[k], units[k])}</td>
              {d.observed && <td>{v(d.observed[k], units[k])}</td>}
            </tr>
          ))}
        </tbody>
      </table>
      <p className="mt-2 text-xs text-slate-600">
        Comfort: {d.insight.comfort_level.replace("_", " ")} &middot;{" "}
        {d.insight.outdoor_friendly ? "outdoor friendly" : "outdoor not recommended"}
      </p>
      {d.insight.risks.length > 0 && (
        <ul className="mt-1 list-disc pl-4 text-xs text-red-700">
          {d.insight.risks.map((r) => <li key={r.label}>{r.label} (severity {r.severity}/5)</li>)}
        </ul>
      )}
    </article>
  );
}

function ErrorTable({ days, units }: { days: Day[]; units: Record<string, string> }) {
  return (
    <div className="card overflow-x-auto">
      <h3 className="font-semibold">Absolute error (|ML forecast - observed|)</h3>
      <table className="mt-2 w-full text-sm">
        <thead>
          <tr className="text-left text-xs text-slate-500">
            <th className="font-medium">Date</th>
            {KEYS.map((k) => <th key={k} className="font-medium">{LABEL[k]}</th>)}
          </tr>
        </thead>
        <tbody>
          {days.map((d) => (
            <tr key={d.date} className="border-t border-slate-100">
              <td className="py-0.5">{d.date}</td>
              {KEYS.map((k) => (
                <td key={k}>{d.observed ? v(Math.abs(d.predicted[k] - d.observed[k]), units[k]) : "-"}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function Chart({ days, units }: { days: Day[]; units: Record<string, string> }) {
  const W = 640, H = 240, L = 40, R = 40, T = 16, B = 28;
  const n = days.length;
  const x = (i: number) => (n === 1 ? (L + W - R) / 2 : L + (i * (W - L - R)) / (n - 1));
  const temps = days.flatMap((d) => [d.predicted.temp_min, d.predicted.temp_max]);
  const tMin = Math.floor(Math.min(...temps) - 1), tMax = Math.ceil(Math.max(...temps) + 1);
  const y = (t: number) => T + ((tMax - t) / (tMax - tMin)) * (H - T - B);
  const rMax = Math.max(1, ...days.map((d) => d.predicted.rain_sum));
  const yr = (r: number) => H - B - (r / rMax) * (H - T - B);
  const line = (k: "temp" | "temp_min" | "temp_max") => days.map((d, i) => `${x(i)},${y(d.predicted[k])}`).join(" ");
  const band = `${line("temp_max")} ${days.map((d, i) => `${x(i)},${y(d.predicted.temp_min)}`).reverse().join(" ")}`;
  const bw = Math.min(28, (W - L - R) / (n * 1.6));
  return (
    <figure className="card">
      <figcaption className="mb-2 font-semibold">
        ML forecast: temperature min / mean / max ({units.temp}) and rain ({units.rain_sum})
      </figcaption>
      <svg viewBox={`0 0 ${W} ${H}`} className="w-full" role="img"
        aria-label="Chart of forecast minimum, mean and maximum temperature with rain bars per day">
        {days.map((d, i) => (
          <rect key={d.date} x={x(i) - bw / 2} y={yr(d.predicted.rain_sum)} width={bw}
            height={H - B - yr(d.predicted.rain_sum)} fill="#38bdf8" opacity={0.45} />
        ))}
        <polygon points={band} fill="#f97316" opacity={0.15} />
        <polyline points={line("temp_max")} fill="none" stroke="#ef4444" strokeWidth={2} />
        <polyline points={line("temp")} fill="none" stroke="#f97316" strokeWidth={2.5} />
        <polyline points={line("temp_min")} fill="none" stroke="#3b82f6" strokeWidth={2} />
        {days.map((d, i) => (
          <g key={d.date}>
            <circle cx={x(i)} cy={y(d.predicted.temp)} r={3.5} fill="#f97316" />
            <text x={x(i)} y={H - 8} textAnchor="middle" fontSize={11} fill="#475569">{d.date.slice(5)}</text>
          </g>
        ))}
        <text x={4} y={T + 4} fontSize={10} fill="#475569">{tMax}{units.temp}</text>
        <text x={4} y={H - B} fontSize={10} fill="#475569">{tMin}{units.temp}</text>
        <text x={W - 4} y={T + 4} fontSize={10} textAnchor="end" fill="#0284c7">{rMax.toFixed(1)}{units.rain_sum}</text>
      </svg>
      <p className="mt-1 text-xs text-slate-600">
        <span className="text-red-500">max</span> / <span className="text-orange-500">mean</span> /{" "}
        <span className="text-blue-500">min</span> temperature (left axis), <span className="text-sky-600">rain bars</span> (right axis).
      </p>
    </figure>
  );
}
