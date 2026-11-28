"""Serving-only fast path: numerically equivalent predictors for the fitted sklearn estimators.

sklearn's per-call overhead (input validation + one Cython call per tree) costs ~5-10 ms for a single
row; recursive 7-day forecasting makes 49 such calls, which is seconds on a 0.1-CPU container.
`compile_model` turns the estimator into plain numpy arrays; tests assert equality with sklearn.
Anything unsupported falls back to the original `.predict`.
"""
import numpy as np
from sklearn.compose import TransformedTargetRegressor
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


class _Trees:
    """All trees of a HistGradientBoostingRegressor evaluated together, level by level."""

    def __init__(self, est: HistGradientBoostingRegressor):
        trees = [p[0].nodes for p in est._predictors]
        n = max(len(t) for t in trees)
        pad = lambda f, fill: np.array([np.pad(t[f], (0, n - len(t)), constant_values=fill) for t in trees])
        self.feat, self.thr = pad("feature_idx", 0).astype(np.intp), pad("num_threshold", 0.0)
        self.left, self.right = pad("left", 0).astype(np.intp), pad("right", 0).astype(np.intp)
        self.leaf, self.mleft = pad("is_leaf", 1).astype(bool), pad("missing_go_to_left", 0).astype(bool)
        self.value = pad("value", 0.0)
        self.depth = int(max(t["depth"].max() for t in trees))
        self.base = float(np.ravel(est._baseline_prediction)[0])
        self.t = np.arange(len(trees))

    def predict(self, X):
        X = np.asarray(X, dtype=np.float64)
        idx = np.zeros((len(X), len(self.t)), dtype=np.intp)
        rows = np.arange(len(X))[:, None]
        for _ in range(self.depth):
            x = X[rows, self.feat[self.t, idx]]
            go_left = np.where(np.isnan(x), self.mleft[self.t, idx], x <= self.thr[self.t, idx])
            nxt = np.where(go_left, self.left[self.t, idx], self.right[self.t, idx])
            idx = np.where(self.leaf[self.t, idx], idx, nxt)
        return self.base + self.value[self.t, idx].sum(axis=1)


class _Linear:
    def __init__(self, scaler: StandardScaler, ridge: Ridge):
        self.w = ridge.coef_ / scaler.scale_
        self.b = float(ridge.intercept_ - np.dot(self.w, scaler.mean_))

    def predict(self, X):
        return np.asarray(X, dtype=np.float64) @ self.w + self.b


class _Transformed:
    def __init__(self, inner, inverse):
        self.inner, self.inverse = inner, inverse

    def predict(self, X):
        return self.inverse(self.inner.predict(X))


def compile_model(est):
    """Return an object with .predict(X) -> 1-D array, equivalent to est.predict."""
    if isinstance(est, TransformedTargetRegressor) and est.transformer is None and est.inverse_func is not None:
        inner = compile_model(est.regressor_)
        return est if inner is est.regressor_ else _Transformed(inner, est.inverse_func)
    if (isinstance(est, HistGradientBoostingRegressor) and est.is_categorical_ is None
            and getattr(est, "_preprocessor", None) is None and est.n_trees_per_iteration_ == 1):
        return _Trees(est)
    if (isinstance(est, Pipeline) and len(est.steps) == 2 and isinstance(est.steps[0][1], StandardScaler)
            and isinstance(est.steps[1][1], Ridge) and est.steps[1][1].coef_.ndim == 1):
        return _Linear(est.steps[0][1], est.steps[1][1])
    return est
