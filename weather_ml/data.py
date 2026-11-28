"""Data loading (local dates) and Open-Meteo history fetch with the same units as the training CSV."""
from pathlib import Path

import httpx
import pandas as pd

from .schema import OPEN_METEO_DAILY_VARS, TARGETS

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DATA_PATH = ROOT / "data" / "weather_vn_2125.csv"
DEFAULT_LOCATIONS_PATH = ROOT / "data" / "geographical_information.csv"
ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"
TZ = "Asia/Ho_Chi_Minh"


def load_history(path=None) -> pd.DataFrame:
    """CSV stamps are local midnight stored as UTC (e.g. 17:00Z); convert to the naive local calendar date."""
    df = pd.read_csv(path or DEFAULT_DATA_PATH)
    df["date"] = pd.to_datetime(df["date"], utc=True).dt.tz_convert(TZ).dt.tz_localize(None).dt.normalize()
    df = df[["date", "location", *TARGETS]]
    return df.sort_values(["location", "date"]).reset_index(drop=True)


def load_locations(path=None, data_path=None) -> pd.DataFrame:
    geo = pd.read_csv(path or DEFAULT_LOCATIONS_PATH, usecols=["location", "lat", "lon"])
    meta = pd.read_csv(data_path or DEFAULT_DATA_PATH, usecols=["location", "terrain", "area", "climate_zone"])
    meta = meta.drop_duplicates("location")
    out = geo.merge(meta, on="location", how="inner", validate="1:1")
    return out[["location", "lat", "lon", "terrain", "area", "climate_zone"]].sort_values("location").reset_index(drop=True)


def fetch_open_meteo_history(lat, lon, start_date, end_date, timeout=8.0, client=None) -> pd.DataFrame:
    """Daily observations [date, *TARGETS] for local dates start..end (inclusive)."""
    params = {"latitude": lat, "longitude": lon, "start_date": str(pd.Timestamp(start_date).date()),
              "end_date": str(pd.Timestamp(end_date).date()), "timezone": "auto",
              "daily": ",".join(OPEN_METEO_DAILY_VARS)}
    try:
        r = (client or httpx).get(ARCHIVE_URL, params=params, timeout=timeout)
        r.raise_for_status()
        daily = r.json()["daily"]
    except (httpx.HTTPError, KeyError, ValueError) as e:
        raise RuntimeError(f"Open-Meteo history fetch failed: {e!r}") from e
    df = pd.DataFrame(daily).rename(columns={"time": "date", **OPEN_METEO_DAILY_VARS})
    if df.empty or df[TARGETS].isna().any().any():
        raise RuntimeError("Open-Meteo returned empty or missing values for the requested window")
    df["date"] = pd.to_datetime(df["date"]).dt.normalize()
    return df[["date", *TARGETS]].astype({t: "float64" for t in TARGETS})
