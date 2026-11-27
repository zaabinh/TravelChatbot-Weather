from pydantic import BaseModel, Field
from typing import List, Literal, Optional


class TravelAdvice(BaseModel):
    summary: str = Field(
        ...,
        description="Tóm tắt ngắn gọn tình hình thời tiết cho du lịch"
    )

    comfort_level: Literal[
        "rất dễ chịu",
        "dễ chịu",
        "trung bình",
        "khó chịu",
        "nguy hiểm"
    ] = Field(..., description="Mức độ dễ chịu cho du lịch")

    risks: List[str] = Field(
        description="Các rủi ro chính cần lưu ý"
    )

    notes: Optional[str] = Field(
        None,
        description="Ghi chú bổ sung cho người dùng"
    )

    outfit_suggestion: str = Field(
        ...,
        description="Gợi ý trang phục"
    )

    recommended_activities: List[str] = Field(
        description="Hoạt động nên làm"
    )

    avoid_activities: List[str] = Field(
        description="Hoạt động nên tránh"
    )

    travel_tips: List[str] = Field(
        description="Mẹo du lịch thực tế"
    )

