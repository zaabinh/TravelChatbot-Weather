"""Reproducible training + evaluation of the 7-day weather models.

    python model_build/train.py --out models/v1            # full run (writes docs/figures, models/v1)
    python model_build/train.py --out models/quick --quick # smoke run (figures go to <out>/figures)

Protocol: chronological split train 2021-2023 / validation 2024 / test 2025(+2026-01-01).
Selection stage: Climatology + models fit on train only, chosen per target by validation MAE at h=1
(teacher-forced), sanity-checked by recursive validation. Final stage: refit climatology + winners on
train+val, evaluate ONCE on test with recursive_forecast for every issue date that has a full 7-day horizon.
"""
import argparse
import json
import statistics
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import TransformedTargetRegressor
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.inspection import permutation_importance
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from weather_ml.artifacts import load_bundle, save_bundle  # noqa: E402
from weather_ml.data import load_history, load_locations  # noqa: E402
from weather_ml.features import FEATURE_COLUMNS, Climatology, build_features  # noqa: E402
from weather_ml.forecast import recursive_forecast  # noqa: E402
from weather_ml.schema import TARGETS, UNITS  # noqa: E402

SEED = 42
TRAIN_END, VAL_START, VAL_END, TEST_START = "2023-12-31", "2024-01-01", "2024-12-31", "2025-01-01"
HORIZONS = range(1, 8)
METHODS = ["model", "persistence", "climatology", "ma7"]
SEASONS = {12: "DJF", 1: "DJF", 2: "DJF", 3: "MAM", 4: "MAM", 5: "MAM", 6: "JJA", 7: "JJA", 8: "JJA",
           9: "SON", 10: "SON", 11: "SON"}


# ---------------------------------------------------------------- candidates
def candidates(target, quick):
    """(algorithm, params, log1p_target) specs; built by make_model."""
    hgb = [dict(max_iter=200, learning_rate=0.08, max_leaf_nodes=15, min_samples_leaf=100, l2_regularization=1.0),
           dict(max_iter=300, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=50, l2_regularization=1.0),
           dict(max_iter=200, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=200, max_depth=6)]
    rf = []  # RF (60 trees) cost ~35 s/fit and ~4x slower recursive inference; excluded after a timing check
    ridge = [dict(alpha=1.0), dict(alpha=100.0)]
    if quick:
        hgb, rf, ridge = hgb[:1], [], ridge[:1]
    specs = [("Ridge", p, False) for p in ridge] + [("HistGradientBoosting", p, False) for p in hgb] \
        + [("RandomForest", p, False) for p in rf]
    if target == "rain_sum":  # skewed, zero-heavy: also try log1p target
        specs += [("Ridge", ridge[0], True), ("HistGradientBoosting", hgb[0], True)]
    return specs


def make_model(algo, params, log1p):
    if algo == "Ridge":
        m = make_pipeline(StandardScaler(), Ridge(**params))
    elif algo == "HistGradientBoosting":
        m = HistGradientBoostingRegressor(random_state=SEED, **params)
    else:
        m = RandomForestRegressor(random_state=SEED, n_jobs=-1, **params)
    if log1p:
        m = TransformedTargetRegressor(m, func=np.log1p, inverse_func=np.expm1, check_inverse=False)
    return m


# ---------------------------------------------------------------- data helpers
def labelled_features(hist, locs, clim):
    F = build_features(hist, locs, clim)
    F = F.merge(hist, on=["location", "date"], how="left")
    return F.dropna(subset=FEATURE_COLUMNS)  # drops the 30-day warm-up per location


def mets(y, p):
    e = np.asarray(p) - np.asarray(y)
    y = np.asarray(y)
    sst = ((y - y.mean()) ** 2).sum()
    return {"mae": float(np.abs(e).mean()), "rmse": float(np.sqrt((e ** 2).mean())),
            "r2": float(1 - (e ** 2).sum() / sst) if sst > 0 else float("nan"), "bias": float(e.mean()), "n": int(len(y))}


# ---------------------------------------------------------------- rolling-origin evaluation
def rolling_eval(models, clim, hist, locs, issues, horizon=7):
    """Long frame: location, issue_date, date, horizon, <t> (actual), <t>|model/persistence/climatology/ma7."""
    P = pd.concat([recursive_forecast(models, hist, locs, clim, d, horizon) for d in issues], ignore_index=True)
    A = P[["location", "issue_date", "date", "horizon"]].copy()
    obs = hist.set_index(["location", "date"])[TARGETS]
    key = pd.MultiIndex.from_arrays([A["location"], A["date"]])
    ikey = pd.MultiIndex.from_arrays([A["location"], A["issue_date"]])
    ma = hist.set_index("date").groupby("location")[TARGETS].rolling(7).mean()  # index (location, date)
    clim_pred = clim.lookup(A["location"], A["date"])
    for t in TARGETS:
        A[t] = obs[t].reindex(key).to_numpy()
        A[f"{t}|model"] = P[t].to_numpy()
        A[f"{t}|persistence"] = obs[t].reindex(ikey).to_numpy()
        A[f"{t}|climatology"] = clim_pred[t].to_numpy()
        A[f"{t}|ma7"] = ma[t].reindex(ikey).to_numpy()
    assert not A.isna().any().any(), "NaN in evaluation frame"
    return A


def table(A, by=None, horizons=HORIZONS):
    """{target: {method: {h: metrics}}} (by=None) over all rows of A."""
    out = {}
    for t in TARGETS:
        out[t] = {m: {int(h): mets(g[t], g[f"{t}|{m}"]) for h, g in A.groupby("horizon") if h in horizons}
                  for m in METHODS}
    return out


def best_baseline(res_t, h):
    name = min(["persistence", "climatology", "ma7"], key=lambda m: res_t[m][h]["mae"])
    return name, res_t[name][h]["mae"]


def extra_analyses(A):
    """Zone/season breakdowns, rain wet/dry analysis and extremes."""
    locs = load_locations()
    A = A.merge(locs[["location", "climate_zone"]], on="location")
    A["season"] = A["date"].dt.month.map(SEASONS)
    out = {"by_zone": {}, "by_season": {}, "rain": {}, "extremes": {}}
    for t in TARGETS:
        out["by_zone"][t] = {z: {m: {int(h): mets(gh[t], gh[f"{t}|{m}"]) for h, gh in g[g.horizon.isin([1, 3, 7])].groupby("horizon")}
                                 for m in METHODS} for z, g in A.groupby("climate_zone")}
        out["by_season"][t] = {s: {m: {int(h): mets(gh[t], gh[f"{t}|{m}"]) for h, gh in g[g.horizon.isin([1, 3, 7])].groupby("horizon")}
                                   for m in METHODS} for s, g in A.groupby("season")}
    for h in (1, 3, 7):
        g = A[A.horizon == h]
        wet = g["rain_sum"] >= 1.0
        out["rain"][h] = {}
        for m in METHODS:
            p = g[f"rain_sum|{m}"] >= 1.0
            tp, fp, fn = int((p & wet).sum()), int((p & ~wet).sum()), int((~p & wet).sum())
            prec, rec = tp / max(tp + fp, 1), tp / max(tp + fn, 1)
            out["rain"][h][m] = {"mae_wet": float((g.loc[wet, f"rain_sum|{m}"] - g.loc[wet, "rain_sum"]).abs().mean()),
                                 "mae_dry": float((g.loc[~wet, f"rain_sum|{m}"] - g.loc[~wet, "rain_sum"]).abs().mean()),
                                 "precision": prec, "recall": rec,
                                 "f1": 2 * prec * rec / (prec + rec) if prec + rec else 0.0,
                                 "wet_fraction": float(wet.mean())}
        q95 = float(A["rain_sum"].quantile(0.95))
        for name, t, mask in (("rain_top5pct", "rain_sum", g["rain_sum"] >= q95), ("temp_max_ge_35", "temp_max", g["temp_max"] >= 35)):
            out["extremes"].setdefault(name, {"threshold": q95 if t == "rain_sum" else 35.0})[h] = {
                m: {k: mets(g.loc[mask, t], g.loc[mask, f"{t}|{m}"])[k] for k in ("mae", "bias", "n")} for m in METHODS}
    return out


# ---------------------------------------------------------------- original leaky protocol (reproduction only)
def leaky_reproduction(hist, locs):
    """Re-creates the ORIGINAL temp notebook: rolling mean/std include the current day and
    change = t - t.shift(1) (=> exact target reconstruction), per-zone Ridge(alpha=0.1), split 2025-01-01,
    raw MAE (the notebook multiplied it by 100)."""
    df = hist.merge(locs[["location", "climate_zone", "terrain"]], on="location").sort_values(["location", "date"]).copy()
    g = df.groupby("location")["temp"]
    df["dayofyear"], df["month"] = df["date"].dt.dayofyear, df["date"].dt.month
    df["season"] = df["month"] // 4
    df["month_sin"], df["month_cos"] = np.sin(2 * np.pi * df["month"] / 12), np.cos(2 * np.pi * df["month"] / 12)
    for k in (1, 3, 7):
        df[f"lag_{k}"] = g.shift(k)
    for w in (3, 7, 14):
        df[f"rmean_{w}"] = g.rolling(w).mean().droplevel(0)  # includes the current (target) day
        df[f"rstd_{w}"] = g.rolling(w).std().droplevel(0)
    df["change"] = g.diff()  # t - t_{-1}
    for tr in ("coastal", "highland", "lowland"):
        df[f"{tr}_flag"] = (df["terrain"] == tr).astype(int)
    df = df.dropna()
    feats = [c for c in df.columns if c not in ["date", "location", "climate_zone", "terrain", "area", *TARGETS]]
    preds = []
    for _, z in df.groupby("climate_zone"):
        tr, te = z[z.date < TEST_START], z[z.date >= TEST_START]
        preds.append(pd.DataFrame({"y": te["temp"], "p": Ridge(alpha=0.1).fit(tr[feats], tr["temp"]).predict(te[feats])}))
    r = pd.concat(preds)
    m = mets(r["y"], r["p"])
    return {"features": feats, "raw_mae_degC": m["mae"], "rmse": m["rmse"], "r2": m["r2"],
            "mae_x100_as_originally_reported": m["mae"] * 100, "n_test_rows": m["n"]}


# ---------------------------------------------------------------- latency / memory
def measure_serving(out_dir, hist, locs, n=15):
    b = load_bundle(out_dir)
    loc = locs.iloc[[0]]
    h = hist[hist.location == loc.location.iloc[0]]
    issue = pd.Timestamp("2025-06-30")
    recursive_forecast(b.models, h, loc, b.climatology, issue, 7)  # warm-up
    ts = []
    for _ in range(n):
        t0 = time.perf_counter()
        recursive_forecast(b.models, h, loc, b.climatology, issue, 7)
        ts.append((time.perf_counter() - t0) * 1000)
    code = ("import sys,psutil;sys.path.insert(0,r'%s');import pandas as pd;"
            "from weather_ml.artifacts import load_bundle;from weather_ml.data import *;from weather_ml.forecast import recursive_forecast;"
            "b=load_bundle(r'%s');H=load_history();L=load_locations().iloc[[0]];H=H[H.location==L.location.iloc[0]];"
            "recursive_forecast(b.models,H,L,b.climatology,pd.Timestamp('2025-06-30'),7);"
            "m=psutil.Process().memory_info();print(getattr(m,'peak_wset',m.rss)/2**20)" % (ROOT, Path(out_dir).resolve()))
    try:
        rss = float(subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True).stdout.strip())
    except Exception as e:  # psutil missing etc.
        rss = None
        print("peak RSS not measured:", e)
    return {"latency_ms_median": statistics.median(ts), "latency_ms_min": min(ts), "latency_ms_max": max(ts), "runs": n,
            "peak_process_mem_mb_including_python_and_imports": rss}


# ---------------------------------------------------------------- figures
def make_figures(figdir, res, A, extra, models, Xtest, hist):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figdir.mkdir(parents=True, exist_ok=True)
    kw = dict(dpi=110, bbox_inches="tight")
    sty = {"model": ("C0", "-", "o"), "persistence": ("C1", "--", "s"), "climatology": ("C2", "--", "^"), "ma7": ("C3", ":", "d")}
    fig, ax = plt.subplots(2, 4, figsize=(16, 7))
    for a, t in zip(ax.ravel(), TARGETS):
        for m in METHODS:
            c, ls, mk = sty[m]
            a.plot(list(HORIZONS), [res[t][m][h]["mae"] for h in HORIZONS], color=c, ls=ls, marker=mk, label=m)
        a.set_title(f"{t} ({UNITS[t]})"); a.set_xlabel("horizon (days)"); a.set_ylabel("MAE"); a.grid(alpha=.3)
    ax.ravel()[0].legend(); ax.ravel()[-1].axis("off")
    fig.suptitle("Test MAE by horizon, recursive forecast, 2025"); fig.tight_layout(); fig.savefig(figdir / "mae_by_horizon.png", **kw); plt.close(fig)

    loc = "Hà Nội" if "Hà Nội" in set(A.location) else sorted(set(A.location))[0]
    w = A[(A.location == loc) & (A.date >= "2025-06-01") & (A.date <= "2025-08-31")]
    fig, ax = plt.subplots(3, 2, figsize=(14, 8), sharex=True)
    for j, h in enumerate((1, 3)):
        g = w[w.horizon == h]
        for i, t in enumerate(("temp", "humidity", "rain_sum")):
            ax[i, j].plot(g.date, g[t], "k", lw=1.2, label="actual"); ax[i, j].plot(g.date, g[f"{t}|model"], "C0", lw=1, label="model")
            ax[i, j].set_ylabel(f"{t} ({UNITS[t]})"); ax[i, j].grid(alpha=.3)
        ax[0, j].set_title(f"{loc}, horizon {h} day(s), Jun-Aug 2025")
    ax[0, 0].legend(); fig.autofmt_xdate(); fig.tight_layout(); fig.savefig(figdir / "actual_vs_predicted.png", **kw); plt.close(fig)

    fig, ax = plt.subplots(2, 4, figsize=(16, 7))
    g = A[A.horizon == 1]
    for a, t in zip(ax.ravel(), TARGETS):
        e = g[f"{t}|model"] - g[t]; lim = e.abs().quantile(.995)
        a.hist(e.clip(-lim, lim), bins=60, color="C0"); a.axvline(0, color="k", lw=.8); a.set_title(f"{t} residual (pred - actual), h=1"); a.set_xlabel(UNITS[t])
    ax.ravel()[-1].axis("off"); fig.tight_layout(); fig.savefig(figdir / "residuals_h1.png", **kw); plt.close(fig)

    zones = sorted(extra["by_zone"]["temp"])
    fig, ax = plt.subplots(2, 4, figsize=(18, 8))
    for a, t in zip(ax.ravel(), TARGETS):
        x = np.arange(len(zones))
        bb = [min(extra["by_zone"][t][z][m][3]["mae"] for m in ("persistence", "climatology", "ma7")) for z in zones]
        a.bar(x - .2, [extra["by_zone"][t][z]["model"][3]["mae"] for z in zones], .4, label="model")
        a.bar(x + .2, bb, .4, label="best baseline"); a.set_xticks(x); a.set_xticklabels(zones, rotation=70, ha="right", fontsize=7)
        a.set_title(f"{t} MAE by climate zone, h=3 ({UNITS[t]})")
    ax.ravel()[0].legend(); ax.ravel()[-1].axis("off"); fig.tight_layout(); fig.savefig(figdir / "mae_by_zone_h3.png", **kw); plt.close(fig)

    fig, ax = plt.subplots(1, 2, figsize=(14, 5))
    s = Xtest.sample(min(4000, len(Xtest)), random_state=SEED)
    for a, t in zip(ax, ("temp", "rain_sum")):
        r = permutation_importance(models[t], s[FEATURE_COLUMNS], s[t], scoring="neg_mean_absolute_error", n_repeats=3,
                                   random_state=SEED, n_jobs=1)
        top = np.argsort(r.importances_mean)[-15:]
        a.barh([FEATURE_COLUMNS[i] for i in top], r.importances_mean[top]); a.set_title(f"{t}: permutation importance (MAE increase), h=1 rows")
    fig.tight_layout(); fig.savefig(figdir / "feature_importance.png", **kw); plt.close(fig)


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="models/v1")
    ap.add_argument("--quick", action="store_true", help="fewer candidates / issue dates; smoke test only")
    ap.add_argument("--skip-test-eval", action="store_true", help="stop after selection + validation (never touches test)")
    ap.add_argument("--figures-dir", default=None)
    a = ap.parse_args()
    t_start = time.time()
    out = (ROOT / a.out) if not Path(a.out).is_absolute() else Path(a.out)
    figdir = Path(a.figures_dir) if a.figures_dir else (out / "figures" if a.quick else ROOT / "docs" / "figures")
    np.random.seed(SEED)
    hist, locs = load_history(), load_locations()
    print(f"data: {hist.date.min().date()}..{hist.date.max().date()}, {hist.location.nunique()} locations")

    # --- selection stage: everything fit on train only
    tr_h = hist[hist.date <= TRAIN_END]
    clim_tr = Climatology().fit(tr_h)
    F = labelled_features(hist, locs, clim_tr)
    Ftr, Fva = F[F.date <= TRAIN_END], F[(F.date >= VAL_START) & (F.date <= VAL_END)]
    selection, chosen = {}, {}
    for t in TARGETS:
        rows = []
        for algo, params, log in candidates(t, a.quick):
            t0 = time.time()
            m = make_model(algo, params, log).fit(Ftr[FEATURE_COLUMNS], Ftr[t])
            rows.append({"algorithm": algo, "params": params, "log1p_target": log,
                         "val_mae_h1_teacher_forced": mets(Fva[t], m.predict(Fva[FEATURE_COLUMNS]))["mae"], "fit_s": time.time() - t0})
            print(f"  {t:12s} {algo:22s} {params} log={log} val_mae={rows[-1]['val_mae_h1_teacher_forced']:.4f}")
        selection[t] = rows
        chosen[t] = min(rows, key=lambda r: r["val_mae_h1_teacher_forced"])
    # persistence/climatology teacher-forced validation reference (train-only clim)
    val_ref = {t: {"persistence": mets(Fva[t], Fva[f"{t}_lag_1"])["mae"], "climatology": mets(Fva[t], Fva[f"{t}_clim"])["mae"]} for t in TARGETS}

    # --- recursive sanity check on weekly 2024 issue dates (train-only fit)
    sel_models = {t: make_model(c["algorithm"], c["params"], c["log1p_target"]).fit(Ftr[FEATURE_COLUMNS], Ftr[t]) for t, c in chosen.items()}
    step = 28 if a.quick else 7
    v_issues = pd.date_range(VAL_START, "2024-12-24", freq=f"{step}D")
    Av = rolling_eval(sel_models, clim_tr, hist, locs, v_issues)
    val_rec = table(Av)
    print("validation recursive done", len(v_issues), "issue dates")
    metrics = {"selection": selection, "validation_teacher_forced_reference": val_ref,
               "validation_recursive": {"issue_dates": len(v_issues), "results": val_rec}}
    if a.skip_test_eval:
        (out).mkdir(parents=True, exist_ok=True)
        (out / "metrics_validation_only.json").write_text(json.dumps(metrics, indent=1), encoding="utf-8")
        return

    # --- final stage: refit on train+val, evaluate once on test
    trva_h = hist[hist.date <= VAL_END]
    clim = Climatology().fit(trva_h)
    F2 = labelled_features(hist, locs, clim)
    Ftv = F2[F2.date <= VAL_END]
    models = {t: make_model(c["algorithm"], c["params"], c["log1p_target"]).fit(Ftv[FEATURE_COLUMNS], Ftv[t]) for t, c in chosen.items()}
    last_issue = hist.date.max() - pd.Timedelta(days=7)
    t_issues = pd.date_range(TEST_START, last_issue, freq="14D" if a.quick else "D")
    print("test issue dates:", len(t_issues), t_issues[0].date(), t_issues[-1].date())
    A = rolling_eval(models, clim, hist, locs, t_issues)
    res = table(A)
    extra = extra_analyses(A)
    Xtest = F2[F2.date >= TEST_START]
    leaky = leaky_reproduction(hist, locs)

    summary = {}
    for t in TARGETS:
        d = {}
        for h in (1, 3, 7):
            n, v = best_baseline(res[t], h)
            d.update({f"test_mae_h{h}": res[t]["model"][h]["mae"], f"baseline_mae_h{h}": v, f"baseline_name_h{h}": n})
        d.update({"test_rmse_h1": res[t]["model"][1]["rmse"], "test_r2_h1": res[t]["model"][1]["r2"],
                  "test_bias_h1": res[t]["model"][1]["bias"], "unit": UNITS[t]})
        summary[t] = d
    last_train = VAL_END
    extra_manifest = {
        "backtest_window": {"start": TEST_START, "end": str(hist.date.max().date())},
        "data_cutoff": last_train,
        "data_cutoff_note": "Deployed models/climatology are fit on 2021-01-01..2024-12-31 only; 2025 is a held-out backtest.",
        "supported_horizons": list(range(1, 8)), "seed": SEED,
        "splits": {"train": ["2021-01-01", TRAIN_END], "validation": [VAL_START, VAL_END],
                   "test": [TEST_START, str(hist.date.max().date())], "final_fit": ["2021-01-01", VAL_END]},
        "algorithms": {t: c["algorithm"] + (" (log1p target)" if c["log1p_target"] else "") for t, c in chosen.items()},
        "params": {t: c["params"] for t, c in chosen.items()}, "metrics": summary}
    save_bundle(out, models, clim, extra_manifest)
    size_mb = {p.name: p.stat().st_size / 2**20 for p in out.glob("*") if p.is_file()}
    serving = measure_serving(out, hist, locs)
    metrics.update({"test": res, "test_issue_dates": len(t_issues), "test_summary": summary, "extra": extra,
                    "leaky_reproduction_temp": leaky, "size_mb": size_mb, "bundle_total_mb": sum(size_mb.values()),
                    "serving": serving, "chosen": {t: {k: c[k] for k in ("algorithm", "params", "log1p_target")} for t, c in chosen.items()}})
    make_figures(figdir, res, A, extra, models, Xtest, hist)
    metrics["train_runtime_s"] = time.time() - t_start
    (out / "metrics.json").write_text(json.dumps(metrics, indent=1, default=float), encoding="utf-8")
    print(f"done in {metrics['train_runtime_s']:.0f}s; bundle {metrics['bundle_total_mb']:.1f} MB")


if __name__ == "__main__":
    main()
