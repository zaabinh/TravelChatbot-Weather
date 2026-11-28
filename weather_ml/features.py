"""Leak-free feature engineering, the single implementation for training and serving.

Design: the row for (location, d) uses only same-location observations with date < d (lags
1,2,3,7; rolling mean 3/7/14 and std 7/14 over shift(1); 30-day rain mean; d-1 minus d-2 change),
cross-target lag-1 values (the recursive forecaster predicts all targets jointly), calendar
(day-of-year / month sin-cos, period 365.25 / 12), static site info (lat, lon, urban, terrain and
climate-zone one-hot over fixed category lists) and climatology (fitted on training rows only,
circularly smoothed +-15 days) for d and an anomaly (lag_1 - climatology at d-1).
Rows must be contiguous daily per location. Targets at d (may be NaN) are never read.
"""
import numpy as np
import pandas as pd

from .schema import CLIMATE_ZONES, TARGETS, TERRAINS

SMOOTH_DAYS = 15
LAGS = (1, 2, 3, 7)
MEANS = (3, 7, 14)
STDS = (7, 14)

FEATURE_COLUMNS = (
    [f"{t}_{s}" for t in TARGETS
     for s in [*(f"lag_{k}" for k in LAGS), *(f"mean_{w}" for w in MEANS), *(f"std_{w}" for w in STDS),
               "chg_1", "anom_1", "clim"]]
    + ["rain_sum_mean_30", "doy_sin", "doy_cos", "month_sin", "month_cos", "lat", "lon", "area_urban"]
    + [f"terrain_{x}" for x in TERRAINS] + [f"zone_{z}" for z in CLIMATE_ZONES]
)


class Climatology:
    """Per (location, day-of-year) smoothed mean of each target; fit on training rows only."""

    def fit(self, history: pd.DataFrame) -> "Climatology":
        h = history.dropna(subset=TARGETS)
        self.locations = sorted(h["location"].unique())
        idx = {l: i for i, l in enumerate(self.locations)}
        sums = np.zeros((len(idx), 366, len(TARGETS)))
        cnt = np.zeros((len(idx), 366, 1))
        li = h["location"].map(idx).to_numpy()
        di = h["date"].dt.dayofyear.to_numpy() - 1
        np.add.at(sums, (li, di), h[TARGETS].to_numpy())
        np.add.at(cnt, (li, di), 1.0)
        ss = sum(np.roll(sums, k, axis=1) for k in range(-SMOOTH_DAYS, SMOOTH_DAYS + 1))
        cc = sum(np.roll(cnt, k, axis=1) for k in range(-SMOOTH_DAYS, SMOOTH_DAYS + 1))
        self.table = np.where(cc > 0, ss / np.maximum(cc, 1), np.nan)
        return self

    def lookup(self, locations, dates) -> pd.DataFrame:
        return pd.DataFrame(self._lookup(locations, dates), columns=TARGETS)

    def _lookup(self, locations, dates) -> np.ndarray:
        li = pd.Index(self.locations).get_indexer(np.asarray(locations))
        if (li < 0).any():
            raise KeyError(f"locations not in climatology: {sorted(set(np.asarray(locations)[li < 0]))}")
        return self.table[li, pd.DatetimeIndex(dates).dayofyear.to_numpy() - 1]


def _shift(x, k, pos):
    """Within-location shift by k rows (rows sorted by location, date); NaN for a location's first k rows."""
    out = np.full(len(x), np.nan)
    out[k:] = x[:-k]
    out[pos < k] = np.nan
    return out


def _roll(x, w, stat, pos):
    """Rolling mean/std (ddof=1) of x over w rows, NaN until a location has w prior rows (pos = row index in group)."""
    v = np.lib.stride_tricks.sliding_window_view(np.concatenate([np.full(w - 1, np.nan), np.asarray(x, float)]), w)
    r = getattr(v, stat)(axis=1, **({"ddof": 1} if stat == "std" else {}))
    return np.where(pos >= w, r, np.nan)


def build_features(history: pd.DataFrame, locations: pd.DataFrame, climatology: Climatology) -> pd.DataFrame:
    """Features for every (location, date) row of `history` (targets at a row's own date are unused).

    Plain numpy on location-sorted rows (positional shifts masked per location): this runs 7 times per
    served forecast, so pandas groupby overhead mattered on a 0.1-CPU host.
    """
    df = history.sort_values(["location", "date"]).reset_index(drop=True)
    loc = df["location"].to_numpy()
    dates = pd.DatetimeIndex(df["date"])
    codes, uniq = pd.factorize(loc)  # sorted rows => each location is one contiguous block
    first = np.r_[0, np.flatnonzero(codes[1:] != codes[:-1]) + 1]
    pos = np.arange(len(df)) - np.repeat(first, np.diff(np.r_[first, len(df)]))
    vals = df[TARGETS].to_numpy(dtype="float64")
    clim = climatology._lookup(loc, dates)
    clim_prev = climatology._lookup(loc, dates - pd.Timedelta(days=1))
    out = {}
    for j, t in enumerate(TARGETS):
        for k in LAGS:
            out[f"{t}_lag_{k}"] = _shift(vals[:, j], k, pos)
        prev = out[f"{t}_lag_1"]
        for w in MEANS:
            out[f"{t}_mean_{w}"] = _roll(prev, w, "mean", pos)
        for w in STDS:
            out[f"{t}_std_{w}"] = _roll(prev, w, "std", pos)
        out[f"{t}_chg_1"] = prev - out[f"{t}_lag_2"]
        out[f"{t}_clim"] = clim[:, j]
        out[f"{t}_anom_1"] = prev - clim_prev[:, j]
    out["rain_sum_mean_30"] = _roll(out["rain_sum_lag_1"], 30, "mean", pos)
    doy = dates.dayofyear.to_numpy() * 2 * np.pi / 365.25
    mon = dates.month.to_numpy() * 2 * np.pi / 12
    out.update(doy_sin=np.sin(doy), doy_cos=np.cos(doy), month_sin=np.sin(mon), month_cos=np.cos(mon))
    st = locations.set_index("location")
    si = st.index.get_indexer(uniq)
    if (si < 0).any():
        raise KeyError("history contains locations missing from `locations`")
    st = st.iloc[si[codes]]
    out["lat"], out["lon"] = st["lat"].to_numpy(), st["lon"].to_numpy()
    out["area_urban"] = (st["area"] == "urban").to_numpy()
    for x in TERRAINS:
        out[f"terrain_{x}"] = (st["terrain"] == x).to_numpy()
    for z in CLIMATE_ZONES:
        out[f"zone_{z}"] = (st["climate_zone"] == z).to_numpy()
    X = pd.DataFrame(np.column_stack([np.asarray(out[c], dtype="float64") for c in FEATURE_COLUMNS]),
                     columns=FEATURE_COLUMNS)
    return pd.concat([df[["location", "date"]], X], axis=1)
