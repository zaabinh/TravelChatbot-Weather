"""Forecast orchestration: history (live fetch or packaged dataset) -> recursive forecast -> insights.

Depends on the shared `weather_ml` package, imported lazily so the API can start and report
not_ready when the package or artifacts are missing.
"""
import threading
import time
from datetime import date, datetime, timedelta, timezone

from ..config import Settings
from ..schemas.api import DayForecast, ForecastRequest, ForecastResponse, LocationInfo
from .insights import build_insight
from .locations import LocationResolver

VN_TZ = timezone(timedelta(hours=7))


class ApiError(Exception):
    def __init__(self, status: int, code: str, message: str):
        self.status, self.code, self.message = status, code, message


class ForecastService:
    def __init__(self, settings: Settings):
        self.s = settings
        self.ready_error: str | None = "loading model artifacts"
        self._cache: dict[str, tuple[float, date, object]] = {}
        self._lock = threading.Lock()
        self._sem = threading.BoundedSemaphore(settings.max_concurrent_inference)

    def load(self) -> None:
        """Load bundle + packaged data once. Never raises; failure is reported via /ready."""
        try:
            from weather_ml.artifacts import load_bundle
            from weather_ml.data import load_history, load_locations
            from weather_ml.fastpredict import compile_model
            from weather_ml.schema import TARGETS, UNITS

            self.bundle = load_bundle(self.s.model_dir)
            # numerically equivalent numpy predictors (tested in tests/test_fastpredict.py)
            self.models = {t: compile_model(m) for t, m in self.bundle.models.items()}
            self.history = load_history()
            self.locations = load_locations().set_index("location")
            self.targets, self.units = list(TARGETS), dict(UNITS)
            self.resolver = LocationResolver(self.locations.index)
            bt = self.bundle.manifest.get("backtest_window") or {}
            self.backtest_window = (bt.get("start"), bt.get("end"))
            self.ready_error = None
        except Exception as e:  # noqa: BLE001 - surfaced through /ready
            self.ready_error = f"{type(e).__name__}: {e}"

    @property
    def model_version(self) -> str:
        return str(self.bundle.manifest.get("model_version", "unknown"))

    def _require_ready(self):
        if self.ready_error:
            raise ApiError(503, "model_not_ready", self.ready_error)

    # -- metadata --------------------------------------------------------
    def location_info(self, name: str) -> LocationInfo:
        r = self.locations.loc[name]
        return LocationInfo(name=name, lat=float(r.lat), lon=float(r.lon), terrain=str(r.terrain),
                            climate_zone=str(r.climate_zone))

    def list_locations(self) -> list[LocationInfo]:
        self._require_ready()
        return [self.location_info(n) for n in sorted(self.locations.index)]

    def model_info(self) -> dict:
        self._require_ready()
        m = self.bundle.manifest
        metrics = m.get("metrics", {}) if isinstance(m.get("metrics"), dict) else {}
        targets = {}
        for t, info in m.get("targets", {}).items():
            tm = metrics.get(t, {}) if isinstance(metrics.get(t), dict) else {}
            targets[t] = {"algorithm": info.get("algorithm"), "unit": info.get("unit"),
                          **{k: v for k, v in tm.items() if k in ("test_mae_h1", "baseline_mae_h1")}}
        start, end = self.backtest_window
        return {"model_version": self.model_version, "created_at": m.get("created_at"),
                "data_cutoff": m.get("data_cutoff"),
                "supported_horizons": m.get("supported_horizons", list(range(1, 8))),
                "backtest_window": {"start": start, "end": end}, "targets": targets,
                "evaluation_report_url": self.s.evaluation_report_url}

    # -- history ---------------------------------------------------------
    def _live_history(self, name: str, issue: date):
        """31 contiguous days ending at the latest fully populated day (issue, issue-1 or issue-2)."""
        import pandas as pd
        from weather_ml.data import fetch_open_meteo_history
        from weather_ml.schema import REQUIRED_HISTORY_DAYS

        with self._lock:
            hit = self._cache.get(name)
            if hit and time.time() - hit[0] < self.s.history_ttl_s and hit[1] == issue:
                return hit[2]
        r = self.locations.loc[name]
        err = None
        for back in range(3):  # archive's newest day(s) may still be NaN -> fetch raises -> trim by one day
            end = issue - timedelta(days=back)
            try:
                df = fetch_open_meteo_history(float(r.lat), float(r.lon), end - timedelta(days=REQUIRED_HISTORY_DAYS), end,
                                              timeout=self.s.history_timeout_s)
            except RuntimeError as e:
                err = e
                continue
            if len(df) == REQUIRED_HISTORY_DAYS + 1:
                df = df.assign(date=pd.to_datetime(df["date"]).dt.normalize(), location=name)
                with self._lock:
                    self._cache[name] = (time.time(), issue, df)
                return df
            err = RuntimeError(f"expected {REQUIRED_HISTORY_DAYS + 1} rows, got {len(df)}")
        raise ApiError(503, "history_unavailable", f"Could not fetch recent observations: {err}")

    # -- main ------------------------------------------------------------
    def forecast(self, req: ForecastRequest) -> ForecastResponse:
        import pandas as pd
        from weather_ml.forecast import recursive_forecast
        from weather_ml.schema import MAX_HORIZON

        t0 = time.perf_counter()
        self._require_ready()
        name = self.resolver.resolve(req.location)
        if name is None:
            raise ApiError(404, "unknown_location", f"Unknown location: {req.location!r}")
        if req.days > MAX_HORIZON:
            raise ApiError(422, "unsupported_horizon", f"days must be 1..{MAX_HORIZON}")

        observed = None
        if req.mode == "backtest":
            start, end = (date.fromisoformat(x) for x in self.backtest_window)
            last_ok = end - timedelta(days=req.days)
            if req.issue_date is None or not (start <= req.issue_date <= last_ok):
                raise ApiError(422, "invalid_date", f"backtest issue_date must be within {start}..{last_ok}")
            issue, source = req.issue_date, "packaged-dataset"
            hist = self.history[self.history["location"] == name]
            observed = hist.set_index("date")
            t1 = time.perf_counter()
        else:
            issue, source = datetime.now(VN_TZ).date() - timedelta(days=1), "open-meteo-archive"
            t1 = time.perf_counter()
            hist = self._live_history(name, issue)
            issue = hist["date"].max().date()  # may be earlier than yesterday if the archive lags
        t2 = time.perf_counter()

        loc_df = self.locations.loc[[name]].reset_index()
        if not self._sem.acquire(timeout=self.s.busy_wait_s):  # bound RAM/CPU use on small instances
            raise ApiError(503, "busy", "Server is busy, retry shortly.")
        try:
            out = recursive_forecast(self.models, hist, loc_df, self.bundle.climatology,
                                     pd.Timestamp(issue), req.days)
        except ValueError as e:
            raise ApiError(503, "history_unavailable", f"History not usable for forecasting: {e}") from e
        finally:
            self._sem.release()
        t3 = time.perf_counter()

        info, area = self.location_info(name), str(self.locations.at[name, "area"])
        days = []
        for _, row in out.sort_values("horizon").iterrows():
            ts = pd.Timestamp(row["date"]).normalize()
            pred = {t: round(float(row[t]), 2) for t in self.targets}
            obs = None
            if observed is not None and ts in observed.index:
                obs = {t: round(float(observed.at[ts, t]), 2) for t in self.targets}
            days.append(DayForecast(date=ts.strftime("%Y-%m-%d"), horizon=int(row["horizon"]), predicted=pred,
                                    observed=obs, insight=build_insight(pred, info.terrain, area)))
        ms = lambda a, b: round((b - a) * 1000, 1)  # noqa: E731
        return ForecastResponse(location=info, mode=req.mode, issue_date=issue.isoformat(), history_source=source,
                                model_version=self.model_version, units=self.units, days=days,
                                timing_ms={"history": ms(t1, t2), "inference": ms(t2, t3), "total": ms(t0, t3)})
