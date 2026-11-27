from pydantic import BaseModel, Field
from typing import Optional, Literal

from enum import Enum


class RegionType(str, Enum):
    coastal = "coastal"
    highland = "highland"
    lowland = "lowland"

class AreaType(str, Enum):
    urban = "urban"
    rural = "rural"


class WeatherData(BaseModel):
    location: str = Field(..., description="Tên địa điểm du lịch")
    datetime: str = Field(..., description="Ngày dự báo")
    region: RegionType = Field(
        ...,
        description="Đặc điểm địa hình của location"
    )
    area: AreaType = Field(
        ..., description="Đặc điểm dân cư của location"
    )

    temp: float = Field(..., description="Nhiệt độ trung bình (°C)")
    temp_max: float = Field(..., description="Nhiệt độ cao nhất (°C)")
    temp_min: float = Field(..., description="Nhiệt độ thấp nhất (°C)")

    humidity: int = Field(..., ge=0, le=100, description="Độ ẩm (%)")

    rain_sum: float = Field(
        0.0,
        description="Lượng mưa trong ngày (mm)"
    )

    wind_speed: float = Field(
        ...,
        description="Tốc độ gió (m/s)"
    )

    cloud_cover: float = Field(
        ...,
        ge=0, le=100,
        description="Mây che phủ (%)"
    )
