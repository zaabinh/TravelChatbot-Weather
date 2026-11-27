from schemas.insights import TravelInsights
from schemas.weather import WeatherData, RegionType, AreaType
from schemas.response import TravelAdvice


# ----------------------
# Outdoor activities (region-specific)
# ----------------------
OUTDOOR_ACTIVITIES_BY_REGION = {
    RegionType.coastal: [
        "Tắm biển",
        "Dạo biển",
        "Chụp ảnh biển",
        "Thể thao nước",
        "Đi du thuyền"
    ],
    RegionType.highland: [
        "Ngắm cảnh",
        "Chụp ảnh thiên nhiên",
        "Leo núi",
        "Trekking",
        "Cắm trại",
        "Trải nghiệm văn hóa"
    ],
    RegionType.lowland: [
        "Dạo bộ thành phố",
        "Tham quan ngoài trời",
        "Tham quan làng quê",
        "Trải nghiệm nông nghiệp"
    ]
}

# ----------------------
# Indoor activities (common)
# ----------------------
INDOOR_ACTIVITIES = [
    "Cà phê, ẩm thực",
    "Mua sắm",
    "Bảo tàng, triển lãm",
    "Hoạt động trong nhà"
]

# ----------------------
# Risk → avoid mapping
# ----------------------
RISK_AVOID_MAP = {
    "Mưa vừa": ["Trekking", "Leo núi"],
    "Mưa to": ["Trekking", "Leo núi", "Tắm biển", "Thể thao nước"],
    "Mưa rất to": ["Tất cả hoạt động ngoài trời"],
    "Gió mạnh": ["Thể thao nước", "Tắm biển", "Đi du thuyền"],
    "Biển động": ["Tắm biển", "Đi du thuyền"],
    "Biển động mạnh": ["Tất cả hoạt động ngoài trời"],
    "Nguy cơ sạt lở đất": ["Leo núi", "Trekking"],
    "Nguy cơ lũ quét": ["Hoạt động ngoài trời"],
    "Ngập cục bộ": ["Dạo bộ thành phố"],
    "Ngập diện rộng": ["Hoạt động ngoài trời"],
    "Nguy cơ bão": ["Hoạt động ngoài trời"],
    "Nắng gắt do ít mây che": ["Leo núi", "Trekking", "Dạo bộ thành phố"]
}


# ----------------------
# Core function
# ----------------------
def generate_travel_advice(
    weather: WeatherData,
    insights: TravelInsights
) -> TravelAdvice:

    comfort = insights.comfort_level
    risks = insights.risks or []

    # ======================================================
    # 1. SUMMARY – thể hiện TẤT CẢ risk quan trọng
    # ======================================================
    SUMMARY_BY_COMFORT = {
        "rất dễ chịu": "Thời tiết rất thuận lợi cho các hoạt động du lịch.",
        "dễ chịu": "Thời tiết khá thuận lợi cho du lịch.",
        "trung bình": "Thời tiết ở mức trung bình, cần lưu ý khi lên kế hoạch.",
        "khó chịu": "Thời tiết không thuận lợi, cần cân nhắc kỹ các hoạt động.",
        "nguy hiểm": "Thời tiết nguy hiểm, không khuyến khích các hoạt động ngoài trời."
    }

    summary_parts = [SUMMARY_BY_COMFORT.get(comfort, "")]

    # Ưu tiên risk nghiêm trọng trước
    IMPORTANT_KEYWORDS = [
        "Nguy cơ bão",
        "Nguy cơ lũ",
        "Mưa rất to",
        "Gió mạnh",
        "Biển động mạnh",
        "Nguy cơ sạt lở đất"
    ]

    important_risks = [
        r for r in risks
        if any(k.lower() in r.lower() for k in IMPORTANT_KEYWORDS)
    ]

    secondary_risks = [
        r for r in risks if r not in important_risks
    ]

    all_risks = important_risks + secondary_risks

    if all_risks:
        summary_parts.append(
            "Các yếu tố thời tiết cần lưu ý: " + ", ".join(all_risks) + "."
        )

    summary = " ".join(summary_parts)

    # ======================================================
    # 2. Outfit suggestion (có cloud cover)
    # ======================================================
    if any("mưa" in r.lower() for r in risks):
        outfit = "Áo khoác chống nước, giày chống trơn trượt"
    elif any("lạnh" in r.lower() for r in risks):
        outfit = "Áo ấm hoặc áo khoác nhẹ"
    elif any("nắng gắt" in r.lower() for r in risks):
        outfit = "Trang phục mỏng nhẹ, mũ rộng vành, kính râm, kem chống nắng"
    elif any("u ám" in r.lower() for r in risks):
        outfit = "Trang phục thoải mái, có thể mang áo khoác mỏng"
    elif any("nóng" in r.lower() for r in risks):
        outfit = "Trang phục mỏng nhẹ, thoáng khí"
    else:
        outfit = "Trang phục thoải mái, giày thể thao"

    # ======================================================
    # 3. Build activities
    # ======================================================
    outdoor_activities = OUTDOOR_ACTIVITIES_BY_REGION.get(weather.region, [])
    indoor_activities = INDOOR_ACTIVITIES.copy()

    if comfort in {"khó chịu", "nguy hiểm"}:
        activities = indoor_activities
    else:
        activities = outdoor_activities + indoor_activities

    # Điều chỉnh theo cloud cover
    if any("u ám" in r.lower() for r in risks):
        activities = [
            a for a in activities
            if a not in {"Chụp ảnh biển", "Chụp ảnh thiên nhiên"}
        ]

    if any("nắng gắt" in r.lower() for r in risks):
        activities = [
            a for a in activities
            if a not in {"Leo núi", "Trekking", "Dạo bộ thành phố"}
        ]

    # ======================================================
    # 4. Avoid activities
    # ======================================================
    avoid = set()
    for r in risks:
        for item in RISK_AVOID_MAP.get(r, []):
            if item == "Tất cả hoạt động ngoài trời":
                avoid.update(outdoor_activities)
            else:
                avoid.add(item)

    activities = [a for a in activities if a not in avoid]

    # ======================================================
    # 5. Travel tips (kết hợp cloud cover)
    # ======================================================
    tips = []

    if any("mưa" in r.lower() for r in risks):
        tips.append("Nên mang theo áo mưa, ô gập và túi chống nước")

    if any("nắng gắt" in r.lower() for r in risks):
        tips.append("Hạn chế hoạt động ngoài trời vào buổi trưa, bổ sung chống nắng")

    if any("u ám" in r.lower() for r in risks):
        tips.append("Theo dõi dự báo mưa và chuẩn bị kế hoạch linh hoạt")

    if any("gió" in r.lower() for r in risks):
        tips.append("Theo dõi thông báo thời tiết và cảnh báo địa phương")

    if comfort in {"khó chịu", "nguy hiểm"}:
        tips.append("Ưu tiên các hoạt động trong nhà để đảm bảo an toàn")

    if not tips:
        tips.append("Thời tiết khá ổn định, có thể linh hoạt điều chỉnh lịch trình")

    # ======================================================
    # 6. Output
    # ======================================================
    return TravelAdvice(
        summary=summary,
        comfort_level=comfort,
        risks=risks,
        notes=insights.notes,
        outfit_suggestion=outfit,
        recommended_activities=activities,
        avoid_activities=list(avoid),
        travel_tips=tips
    )
