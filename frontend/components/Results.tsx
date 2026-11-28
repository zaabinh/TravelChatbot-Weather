import type { Day, Forecast } from "@/lib/api";

const KEYS = ["temp", "temp_min", "temp_max", "humidity", "rain_sum", "wind_speed", "cloud_cover"] as const;
const LABEL: Record<string, string> = {
  temp: "Mean temp", temp_min: "Min", temp_max: "Max", humidity: "Humidity",
  rain_sum: "Rain", wind_speed: "Max wind", cloud_cover: "Cloud cover",
};

const v = (x: number | undefined, unit?: string) => (x == null ? "-" : `${x.toFixed(1)} ${unit ?? ""}`);
const day = (iso: string, opt: Intl.DateTimeFormatOptions) =>
  new Date(iso).toLocaleDateString("en-GB", { ...opt, timeZone: "UTC" });

export function ResultsSkeleton() {
  return <div className="skeleton h-80 w-full rounded-2xl" aria-busy="true" aria-label="Loading forecast" />;
}

export default function Results({ f }: { f: Forecast }) {
  const backtest = f.mode === "backtest";
  // one temperature scale for all days, so bars are comparable side by side
  const temps = f.days.flatMap((d) => [d.predicted.temp_min, d.predicted.temp_max, ...(d.observed ? [d.observed.temp_min, d.observed.temp_max] : [])]);
  const lo = Math.floor(Math.min(...temps)) - 1, hi = Math.ceil(Math.max(...temps)) + 1;
  const rMax = Math.max(5, ...f.days.map((d) => d.predicted.rain_sum));
  return (
    <section aria-labelledby="res-h" className="space-y-4">
      <div className="flex flex-wrap items-baseline justify-between gap-2">
        <h2 id="res-h" className="text-3xl font-bold tracking-tight">{f.location.name}</h2>
        <p className="text-sm text-ink-soft">
          {backtest ? "Backtest issued on " : "Forecast from observations up to "}
          <span className="num font-medium text-ink">{f.issue_date}</span>
          <span className="text-ink-faint"> ({f.location.terrain}, {f.location.climate_zone.replace(/_/g, " ")})</span>
        </p>
      </div>

      <div className="panel overflow-x-auto p-0 sm:p-0">
        <ol className="grid divide-x divide-line" style={{ gridTemplateColumns: `repeat(${f.days.length}, minmax(8.5rem, 1fr))` }}>
          {f.days.map((d, i) => (
            <DayColumn key={d.date} d={d} i={i} lo={lo} hi={hi} rMax={rMax} units={f.units} />
          ))}
        </ol>
      </div>
      <p className="text-xs text-ink-faint">
        Bars show the forecast low to high temperature on one shared scale; the dot is the daily mean.
        {backtest && " The dashed outline is what was actually observed."}
      </p>

      <details className="panel group">
        <summary className="cursor-pointer select-none font-semibold">
          All values{backtest && " with observed and error"}
        </summary>
        <AllValues days={f.days} units={f.units} />
      </details>
    </section>
  );
}

function DayColumn({ d, i, lo, hi, rMax, units }: {
  d: Day; i: number; lo: number; hi: number; rMax: number; units: Record<string, string>;
}) {
  const p = d.predicted, o = d.observed;
  const pct = (t: number) => ((t - lo) / (hi - lo)) * 100;
  const score = d.insight.travel_score;
  return (
    <li className="flex flex-col gap-4 p-4">
      <div>
        <p className="font-semibold">{day(d.date, { weekday: "short" })}</p>
        <p className="num text-sm text-ink-faint">{day(d.date, { day: "numeric", month: "short" })}</p>
      </div>

      <div className="relative h-40" aria-label={`Low ${p.temp_min.toFixed(0)}, high ${p.temp_max.toFixed(0)} ${units.temp}`} role="img">
        {o && (
          <div className="absolute left-1/2 w-9 -translate-x-1/2 rounded-full border border-dashed border-ink-faint"
            style={{ bottom: `${pct(o.temp_min)}%`, height: `${Math.max(pct(o.temp_max) - pct(o.temp_min), 2)}%` }} />
        )}
        <div className="grow-bar absolute w-5 rounded-full bg-gradient-to-t from-rain to-sun"
          style={{ left: "calc(50% - 0.625rem)", bottom: `${pct(p.temp_min)}%`, height: `${Math.max(pct(p.temp_max) - pct(p.temp_min), 2)}%`, animationDelay: `${i * 70}ms` }} />
        <div className="absolute left-1/2 h-2.5 w-2.5 -translate-x-1/2 translate-y-1/2 rounded-full border-2 border-white bg-ink"
          style={{ bottom: `${pct(p.temp)}%` }} />
        <span className="num absolute text-sm font-semibold"  style={{ left: "calc(50% + 1.5rem)", bottom: `${pct(p.temp_max)}%` }}>
          {p.temp_max.toFixed(0)}°
        </span>
        <span className="num absolute translate-y-full text-sm text-ink-soft"  style={{ left: "calc(50% + 1.5rem)", bottom: `${pct(p.temp_min)}%` }}>
          {p.temp_min.toFixed(0)}°
        </span>
      </div>

      <dl className="num space-y-1.5 text-sm">
        <div>
          <div className="flex justify-between"><dt className="text-ink-faint">Rain</dt><dd>{p.rain_sum.toFixed(1)} {units.rain_sum}</dd></div>
          <div className="mt-1 h-1.5 rounded-full bg-rain-tint">
            <div className="h-full rounded-full bg-rain" style={{ width: `${Math.min(100, (p.rain_sum / rMax) * 100)}%` }} />
          </div>
        </div>
        <Row k="Wind" v={`${p.wind_speed.toFixed(0)} ${units.wind_speed}`} />
        <Row k="Humidity" v={`${p.humidity.toFixed(0)}${units.humidity}`} />
        <Row k="Cloud" v={`${p.cloud_cover.toFixed(0)}${units.cloud_cover}`} />
      </dl>

      <div className="mt-auto space-y-2 border-t border-line pt-3">
        <div className="flex items-baseline justify-between text-sm">
          <span className="text-ink-faint">Travel score</span>
          <span className={`num font-semibold ${score >= 70 ? "text-jade" : score >= 45 ? "text-sun" : "text-red-700"}`}>{score}</span>
        </div>
        <p className="text-xs text-ink-soft first-letter:uppercase">
          {d.insight.comfort_level.replace("_", " ")}, {d.insight.outdoor_friendly ? "good for outdoors" : "better indoors"}
        </p>
        {d.insight.risks.length > 0 && (
          <ul className="flex flex-wrap gap-1">
            {d.insight.risks.map((r) => (
              <li key={r.label} className="chip bg-red-50 text-red-800" title={`Severity ${r.severity} of 5`}>{r.label}</li>
            ))}
          </ul>
        )}
      </div>
    </li>
  );
}

const Row = ({ k, v }: { k: string; v: string }) => (
  <div className="flex justify-between"><dt className="text-ink-faint">{k}</dt><dd>{v}</dd></div>
);

function AllValues({ days, units }: { days: Day[]; units: Record<string, string> }) {
  return (
    <div className="mt-4 overflow-x-auto">
      <table className="num w-full text-left text-sm">
        <thead className="text-ink-faint">
          <tr>
            <th className="py-1.5 pr-4 font-medium">Date</th>
            {KEYS.map((k) => <th key={k} className="pr-4 font-medium">{LABEL[k]}</th>)}
          </tr>
        </thead>
        <tbody>
          {days.map((d) => (
            <tr key={d.date} className="border-t border-line align-top">
              <td className="py-1.5 pr-4">{d.date}</td>
              {KEYS.map((k) => (
                <td key={k} className="py-1.5 pr-4">
                  {v(d.predicted[k], units[k])}
                  {d.observed && (
                    <span className="block text-xs text-ink-faint">
                      obs {v(d.observed[k], units[k])}, err {Math.abs(d.predicted[k] - d.observed[k]).toFixed(1)}
                    </span>
                  )}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
