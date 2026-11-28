"""End-to-end through real weather_ml with a tiny real bundle (cheap Ridge models). Only Open-Meteo HTTP is faked."""
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

import pandas as pd
import pytest
from fastapi.testclient import TestClient
from sklearn.linear_model import Ridge

from api_build.app.config import Settings
from api_build.app.main import create_app
from weather_ml.artifacts import save_bundle
from weather_ml.data import load_history, load_locations
from weather_ml.features import FEATURE_COLUMNS, Climatology, build_features
from weather_ml.schema import TARGETS

BT = {"start": "2025-01-01", "end": "2026-01-01"}


@pytest.fixture(scope="module")
def model_dir(tmp_path_factory):
    hist, locs = load_history(), load_locations()
    names = list(locs["location"][:3])
    h = hist[hist["location"].isin(names)]
    clim = Climatology().fit(h[h["date"] < "2024-01-01"])
    X = build_features(h, locs[locs["location"].isin(names)], clim)
    d = X.merge(h, on=["location", "date"]).dropna(subset=FEATURE_COLUMNS + TARGETS)
    models = {t: Ridge(alpha=10.0).fit(d[FEATURE_COLUMNS], d[t]) for t in TARGETS}
    out = tmp_path_factory.mktemp("bundle") / "v-test"
    save_bundle(out, models, clim, {"backtest_window": BT, "data_cutoff": "2026-01-01", "supported_horizons": list(range(1, 8)),
                                    "metrics": {t: {"test_mae_h1": 1.0, "baseline_mae_h1": 2.0} for t in TARGETS}})
    return out


@pytest.fixture(scope="module")
def client(model_dir):
    s = Settings(model_dir=str(model_dir), rate_limit_per_min=10000)
    with TestClient(create_app(s)) as c:
        wait_loaded(c)
        yield c


def wait_loaded(c, timeout=120):
    """The model loads in a background thread at startup; wait until it has finished (ok or failed)."""
    import time
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        r = c.get("/ready")
        if r.status_code == 200 or "loading" not in r.json().get("detail", ""):
            return r
        time.sleep(0.2)
    raise TimeoutError("model did not finish loading")


NAME = lambda c: c.get("/api/v1/locations").json()["locations"][0]["name"]  # noqa: E731


def bt(c, **kw):
    return {"location": NAME(c), "mode": "backtest", "days": 3, "issue_date": "2025-06-10", **kw}


def test_ready_model_locations(client):
    assert client.get("/ready").json() == {"status": "ready", "model_version": "v-test"}
    m = client.get("/api/v1/model").json()
    assert m["backtest_window"] == BT and m["supported_horizons"] == list(range(1, 8))
    assert set(m["targets"]) == set(TARGETS) and m["targets"]["temp"]["test_mae_h1"] == 1.0
    assert len(client.get("/api/v1/locations").json()["locations"]) == 63


def test_backtest_forecast_contract(client):
    r = client.post("/api/v1/forecast", json=bt(client))
    assert r.status_code == 200
    j = r.json()
    assert j["issue_date"] == "2025-06-10" and j["history_source"] == "packaged-dataset" and j["model_version"] == "v-test"
    assert [d["date"] for d in j["days"]] == ["2025-06-11", "2025-06-12", "2025-06-13"]
    for d in j["days"]:
        assert set(d["predicted"]) == set(TARGETS) == set(d["observed"])
        assert {"comfort_level", "travel_score", "outdoor_friendly", "positives", "risks"} <= set(d["insight"])
    assert set(j["timing_ms"]) == {"history", "inference", "total"} and set(j["units"]) == set(TARGETS)


@pytest.mark.parametrize("issue", ["2024-12-31", "2026-01-01", None])
def test_backtest_date_out_of_window(client, issue):
    body = bt(client, issue_date=issue)
    r = client.post("/api/v1/forecast", json=body)
    assert r.status_code == 422 and r.json()["error"]["code"] == "invalid_date"


def test_advisory_end_to_end_rule_based(client):
    j = client.post("/api/v1/advisory", json=bt(client)).json()
    assert j["advisory"]["source"] == "rule_based" and j["advisory"]["fallback_reason"] == "llm_not_configured"
    assert set(j["timing_ms"]) == {"forecast", "advisory", "total"} and len(j["forecast"]["days"]) == 3


def test_concurrent_requests_clean(client):
    with ThreadPoolExecutor(10) as ex:
        rs = list(ex.map(lambda _: client.post("/api/v1/forecast", json=bt(client, days=7)), range(10)))
    codes = {r.status_code for r in rs}
    assert 200 in codes and codes <= {200, 503}
    assert all(r.json()["error"]["code"] == "busy" for r in rs if r.status_code == 503)


# ---- live mode with faked Open-Meteo -------------------------------------------------------------------------
def yesterday():
    return (datetime.now(timezone(timedelta(hours=7))).date() - timedelta(days=1))


def fake_fetch(fail_days=0, always_fail=False):
    base = load_history()
    def f(lat, lon, start, end, timeout=8.0, client=None):
        end = pd.Timestamp(end)
        if always_fail or end.date() > yesterday() - timedelta(days=fail_days):
            raise RuntimeError("Open-Meteo returned empty or missing values")
        df = base[base["location"] == base["location"].iloc[0]].tail(31)[["date", *TARGETS]].copy()
        df["date"] = pd.date_range(end - pd.Timedelta(days=30), end)
        return df
    return f


def live(c):
    c.app.state.svc._cache.clear()
    return c.post("/api/v1/forecast", json={"location": NAME(c), "days": 2})


def test_live_ok(client, monkeypatch):
    monkeypatch.setattr("weather_ml.data.fetch_open_meteo_history", fake_fetch())
    j = live(client).json()
    assert j["history_source"] == "open-meteo-archive" and j["issue_date"] == yesterday().isoformat()
    assert all(d["observed"] is None for d in j["days"])


def test_live_trims_when_latest_day_missing(client, monkeypatch):
    monkeypatch.setattr("weather_ml.data.fetch_open_meteo_history", fake_fetch(fail_days=1))
    r = live(client)
    assert r.status_code == 200, r.text
    assert r.json()["issue_date"] == (yesterday() - timedelta(days=1)).isoformat()


def test_live_fetch_failure_503(client, monkeypatch):
    monkeypatch.setattr("weather_ml.data.fetch_open_meteo_history", fake_fetch(always_fail=True))
    r = live(client)
    assert r.status_code == 503 and r.json()["error"]["code"] == "history_unavailable"


def test_missing_or_corrupt_bundle(tmp_path, model_dir):
    import shutil
    bad = tmp_path / "bad"
    shutil.copytree(model_dir, bad)
    (bad / "model_temp.joblib").write_bytes(b"corrupt")
    for d in (tmp_path / "nope", bad):
        with TestClient(create_app(Settings(model_dir=str(d)))) as c:
            r = wait_loaded(c)
            assert r.status_code == 503 and "loading" not in r.json()["detail"]
            r = c.post("/api/v1/forecast", json={"location": "Hà Nội", "days": 1})
            assert r.status_code == 503 and r.json()["error"]["code"] == "model_not_ready"
            assert c.get("/health").status_code == 200
