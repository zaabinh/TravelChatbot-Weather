"""The serving fast path must reproduce sklearn predictions exactly (training-serving consistency)."""
import sys
from pathlib import Path

import numpy as np
import pytest
from sklearn.compose import TransformedTargetRegressor
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from weather_ml.fastpredict import compile_model  # noqa: E402

rng = np.random.default_rng(0)
X = rng.normal(size=(2000, 8))
X[rng.random(X.shape) < 0.05] = np.nan  # exercise missing-value routing
y = np.nan_to_num(X[:, 0]) * 3 + np.nan_to_num(X[:, 1]) ** 2 + rng.normal(size=2000)
Xc = np.nan_to_num(X)


@pytest.mark.parametrize("est, data", [
    (HistGradientBoostingRegressor(max_iter=50, max_leaf_nodes=15, random_state=0), X),
    (TransformedTargetRegressor(HistGradientBoostingRegressor(max_iter=30, random_state=0),
                                func=np.log1p, inverse_func=np.expm1), X),
    (make_pipeline(StandardScaler(), Ridge(alpha=1.0)), Xc),
])
def test_compiled_matches_sklearn(est, data):
    target = np.abs(y) if isinstance(est, TransformedTargetRegressor) else y
    est.fit(data, target)
    fast = compile_model(est)
    assert fast is not est
    np.testing.assert_allclose(fast.predict(data), est.predict(data), rtol=0, atol=1e-9)
    np.testing.assert_allclose(fast.predict(data[:1]), est.predict(data[:1]), rtol=0, atol=1e-9)


def test_released_bundle_matches_sklearn():
    bundle_dir = ROOT / "models" / "v1"
    if not (bundle_dir / "manifest.json").exists():
        pytest.skip("models/v1 not present")
    from weather_ml.artifacts import load_bundle
    from weather_ml.data import load_history, load_locations
    from weather_ml.features import FEATURE_COLUMNS, build_features

    b = load_bundle(bundle_dir)
    h = load_history()
    Xr = build_features(h[h["date"] >= "2025-06-01"], load_locations(), b.climatology)[FEATURE_COLUMNS].dropna()
    Xr = Xr.sample(500, random_state=0)
    for t, m in b.models.items():
        np.testing.assert_allclose(compile_model(m).predict(Xr), m.predict(Xr), rtol=0, atol=1e-9, err_msg=t)
