"""Request/response models, exactly per the API contract."""
from datetime import date
from typing import Literal, Optional

from pydantic import BaseModel, Field, field_validator


class ForecastRequest(BaseModel):
    location: str = Field(min_length=1, max_length=100)
    mode: Literal["live", "backtest"] = "live"
    days: int = Field(default=3, ge=1, le=7)
    issue_date: Optional[date] = None  # backtest only

    @field_validator("location")
    @classmethod
    def _strip(cls, v: str) -> str:
        return v.strip()


class LocationInfo(BaseModel):
    name: str
    lat: float
    lon: float
    terrain: str
    climate_zone: str


class Values(BaseModel):
    temp: float
    temp_min: float
    temp_max: float
    humidity: float
    rain_sum: float
    wind_speed: float
    cloud_cover: float


class Risk(BaseModel):
    severity: int = Field(ge=1, le=5)
    label: str


class Insight(BaseModel):
    comfort_level: Literal["very_pleasant", "pleasant", "moderate", "unpleasant", "hazardous"]
    travel_score: int = Field(ge=0, le=100)
    outdoor_friendly: bool
    positives: list[str]
    risks: list[Risk]


class DayForecast(BaseModel):
    date: str
    horizon: int
    predicted: Values
    observed: Optional[Values] = None
    insight: Insight


class ForecastTiming(BaseModel):
    history: float
    inference: float
    total: float


class ForecastResponse(BaseModel):
    location: LocationInfo
    mode: Literal["live", "backtest"]
    issue_date: str
    history_source: Literal["open-meteo-archive", "packaged-dataset"]
    model_version: str
    units: dict[str, str]
    days: list[DayForecast]
    timing_ms: ForecastTiming


class Advisory(BaseModel):
    source: Literal["llm", "rule_based"]
    llm_model: Optional[str] = None
    fallback_reason: Optional[str] = None
    suitability: Literal["good", "fair", "poor"]
    summary: str
    risks: list[str]
    recommended_activities: list[str]
    avoid_activities: list[str]
    outfit: list[str]
    tips: list[str]


class AdvisoryTiming(BaseModel):
    forecast: float
    advisory: float
    total: float


class AdvisoryResponse(BaseModel):
    forecast: ForecastResponse
    advisory: Advisory
    timing_ms: AdvisoryTiming
