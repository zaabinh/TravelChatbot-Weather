"""Recursive multi-step forecasting that only ever sees observations up to the issue date."""
import numpy as np
import pandas as pd

from .features import FEATURE_COLUMNS, build_features
from .schema import MAX_HORIZON, REQUIRED_HISTORY_DAYS, TARGETS


def recursive_forecast(models, history, locations, climatology, issue_date, horizon) -> pd.DataFrame:
    """Forecast `horizon` days after `issue_date` for every location in `locations`.

    Step h appends the step h-1 *predictions* as pseudo-observations, never later real data.
    Each location needs REQUIRED_HISTORY_DAYS+1 contiguous days ending at issue_date.
    """
    if not 1 <= horizon <= MAX_HORIZON:
        raise ValueError(f"horizon must be in 1..{MAX_HORIZON}")
    issue = pd.Timestamp(issue_date).normalize()
    n = REQUIRED_HISTORY_DAYS + 1
    h = history[(history["date"] <= issue) & history["location"].isin(locations["location"])]
    h = h.sort_values(["location", "date"]).groupby("location").tail(n)
    expected = pd.date_range(issue - pd.Timedelta(days=n - 1), issue)
    for name, g in h.groupby("location"):
        if not (len(g) == n and (g["date"].to_numpy() == expected.to_numpy()).all()):
            raise ValueError(f"{name}: history must be {n} contiguous days ending {issue.date()}")
    names = sorted(h["location"].unique())
    if len(names) != locations["location"].nunique():
        raise ValueError("history missing for some locations")
    # (location, day, target) cube of the trailing window; numpy keeps the 7-step loop cheap when serving.
    vals = h[TARGETS].to_numpy(dtype="float64").reshape(len(names), n, len(TARGETS))
    col = {t: j for j, t in enumerate(TARGETS)}
    rows = []
    for step in range(1, horizon + 1):
        d = issue + pd.Timedelta(days=step)
        vals = np.concatenate([vals, np.full((len(names), 1, len(TARGETS)), np.nan)], axis=1)
        win = pd.DataFrame(vals.reshape(-1, len(TARGETS)), columns=TARGETS)
        win.insert(0, "location", np.repeat(names, n + 1))
        win.insert(0, "date", np.tile(pd.date_range(d - pd.Timedelta(days=n), d).to_numpy(), len(names)))
        X = build_features(win, locations, climatology)
        X = X[X["date"] == d]
        assert list(X["location"]) == names  # build_features sorts by location like `names`
        Xf = X[FEATURE_COLUMNS]
        p = np.column_stack([np.asarray(models[t].predict(Xf), dtype="float64") for t in TARGETS])
        for t in ("humidity", "cloud_cover"):
            p[:, col[t]] = np.clip(p[:, col[t]], 0, 100)
        for t in ("rain_sum", "wind_speed"):
            p[:, col[t]] = np.maximum(p[:, col[t]], 0)
        p[:, col["temp_min"]] = np.minimum(p[:, col["temp_min"]], p[:, col["temp"]])
        p[:, col["temp_max"]] = np.maximum(p[:, col["temp_max"]], p[:, col["temp"]])
        vals[:, -1, :] = p  # predictions become the pseudo-observations for the next step
        vals = vals[:, 1:, :]  # keep only the needed tail
        pred = pd.DataFrame(p, columns=TARGETS)
        pred.insert(0, "location", names)
        rows.append(pred.assign(issue_date=issue, date=d, horizon=step))
    out = pd.concat(rows, ignore_index=True)
    return out[["location", "issue_date", "date", "horizon", *TARGETS]]
