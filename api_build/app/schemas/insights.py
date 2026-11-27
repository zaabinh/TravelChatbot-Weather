from pydantic import BaseModel, Field
from typing import List, Literal, Optional


class TravelInsights(BaseModel):
    comfort_level: Literal[
        "rất dễ chịu",
        "dễ chịu",
        "trung bình",
        "khó chịu",
        "nguy hiểm"
    ] = Field(..., description="Mức độ dễ chịu cho du lịch")

    risks: List[str] = Field(
        default_factory=list,
        description="Danh sách rủi ro (nóng, mưa lớn, gió mạnh, UV cao...)"
    )

    travel_score: Optional[int] = Field(
        None,
        ge=0,
        le=100,
        description="Điểm đánh giá mức độ phù hợp du lịch (0–100)"
    )

    is_outdoor_friendly: bool = Field(
        ...,
        description="Có phù hợp cho hoạt động ngoài trời hay không"
    )

    notes: Optional[str] = Field(
        None,
        description="Ghi chú bổ sung về thời tiết"
    )

