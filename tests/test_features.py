import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from weather_ml.artifacts import ArtifactError, load_bundle, save_bundle
from weather_ml.data import load_history, load_locations
from weather_ml.features import FEATURE_COLUMNS, Climatology, build_features
from weather_ml.forecast import recursive_forecast
from weather_ml.schema import REQUIRED_HISTORY_DAYS, TARGETS


@pytest.fixture(scope="module")
def real():
    hist, locs = load_history(), load_locations()
    names = sorted(hist["location"].unique())[:4]
    hist, locs = hist[hist["location"].isin(names)], locs[locs["location"].isin(names)]
    clim = Climatology().fit(hist[hist["date"] < "2024-01-01"])
    return hist.reset_index(drop=True), locs.reset_index(drop=True), clim


class LagModel:
    """Cheap estimator: 0.9 * lag_1 + 1 of its own target."""
    def __init__(self, t):
        self.t = t

    def predict(self, X):
        return 0.9 * X[f"{self.t}_lag_1"].to_numpy() + 1.0


MODELS = {t: LagModel(t) for t in TARGETS}


def test_real_data_shape_and_dates():
    h = load_history()
    assert h["location"].nunique() == 63 and not h.isna().any().any()
    assert (h.groupby("location")["date"].diff().dropna() == pd.Timedelta(days=1)).all()
    assert h["date"].min() == pd.Timestamp("2021-01-01")


def test_schema(real):
    hist, locs, clim = real
    X = build_features(hist, locs, clim)
    assert list(X.columns) == ["location", "date", *FEATURE_COLUMNS]
    assert (X[FEATURE_COLUMNS].dtypes == "float64").all()
    assert len(set(FEATURE_COLUMNS)) == len(FEATURE_COLUMNS)
    # warm-up rows only are NaN; later rows are complete
    assert not X[FEATURE_COLUMNS][X.groupby("location").cumcount() >= REQUIRED_HISTORY_DAYS].isna().any().any()
    assert X.equals(build_features(hist, locs, clim))  # deterministic


def test_future_change_does_not_alter_past_features(real):
    hist, locs, clim = real
    cut = pd.Timestamp("2023-06-15")
    base = build_features(hist, locs, clim)
    h2 = hist.copy()
    h2.loc[h2["date"] >= cut, TARGETS] = 1e6
    alt = build_features(h2, locs, clim)
    m = base["date"] <= cut  # features at cut itself use only < cut
    pd.testing.assert_frame_equal(base[m].reset_index(drop=True), alt[m].reset_index(drop=True))


def test_row_independent_of_own_target_and_locations(real):
    hist, locs, clim = real
    base = build_features(hist, locs, clim)
    h2 = hist.copy()
    h2[TARGETS] = h2[TARGETS].astype(float)
    sel = h2["date"] == pd.Timestamp("2024-03-10")
    h2.loc[sel, TARGETS] = np.nan
    alt = build_features(h2, locs, clim)
    r = (base["date"] == "2024-03-10").to_numpy()
    pd.testing.assert_frame_equal(base[r].reset_index(drop=True), alt[r].reset_index(drop=True))
    # per-location independence: dropping other locations leaves a location's rows unchanged
    one = hist["location"].iloc[0]
    solo = build_features(hist[hist["location"] == one], locs, clim)
    pd.testing.assert_frame_equal(base[base["location"] == one].reset_index(drop=True), solo)


def test_climatology_uses_training_rows_only(real):
    hist, locs, _ = real
    a = Climatology().fit(hist[hist["date"] < "2024-01-01"])
    h2 = hist.copy()
    h2.loc[h2["date"] >= "2024-01-01", TARGETS] = 1e6
    b = Climatology().fit(h2[h2["date"] < "2024-01-01"])
    np.testing.assert_array_equal(a.table, b.table)
    assert 5 < a.lookup(hist["location"].iloc[:2], hist["date"].iloc[:2])["temp"].min() < 40


ISSUE = pd.Timestamp("2025-06-30")


def _run(real, hist):
    _, locs, clim = real
    return recursive_forecast(MODELS, hist, locs, clim, ISSUE, 7)


def test_recursive_never_reads_post_issue_data(real):
    hist = real[0]
    base = _run(real, hist)
    for poison in (np.nan, 1e9):
        h2 = hist.copy()
        h2.loc[h2["date"] > ISSUE, TARGETS] = poison
        pd.testing.assert_frame_equal(base, _run(real, h2))
    assert len(base) == 7 * hist["location"].nunique()
    assert base["date"].min() == ISSUE + pd.Timedelta(days=1)


def test_recursive_steps_depend_on_earlier_predictions(real):
    out = _run(real, real[0]).sort_values(["location", "horizon"])
    p = out.pivot(index="location", columns="horizon", values="temp")
    np.testing.assert_allclose(p[2], 0.9 * p[1] + 1.0)
    np.testing.assert_allclose(p[7], 0.9 * p[6] + 1.0)


def test_recursive_constraints_and_gap_error(real):
    hist, locs, clim = real
    bad = {t: type("M", (), {"predict": lambda self, X: np.full(len(X), -50.0)})() for t in TARGETS}
    out = recursive_forecast(bad, hist, locs, clim, ISSUE, 2)
    assert (out["rain_sum"] >= 0).all() and (out["humidity"] >= 0).all() and (out["wind_speed"] >= 0).all()
    assert (out["temp_min"] <= out["temp"]).all() and (out["temp"] <= out["temp_max"]).all()
    with pytest.raises(ValueError):
        recursive_forecast(MODELS, hist[hist["date"] != ISSUE - pd.Timedelta(days=3)], locs, clim, ISSUE, 1)


def test_bundle_roundtrip_and_tamper(real, tmp_path):
    clim = real[2]
    man = save_bundle(tmp_path / "v1", MODELS, clim, {"seed": 0})
    b = load_bundle(tmp_path / "v1")
    assert b.manifest["feature_columns"] == FEATURE_COLUMNS == man["feature_columns"]
    assert set(b.models) == set(TARGETS)
    with (tmp_path / "v1" / "model_temp.joblib").open("ab") as f:
        f.write(b"x")
    with pytest.raises(ArtifactError):
        load_bundle(tmp_path / "v1")
