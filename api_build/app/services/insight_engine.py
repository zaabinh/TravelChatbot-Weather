from schemas.insights import TravelInsights
from schemas.weather import WeatherData, RegionType, AreaType


def generate_insights(weather: WeatherData) -> TravelInsights:
    risks, notes = [], []
    score = 100

    def add_risk(text, penalty=0):
        nonlocal score
        risks.append(text)
        score -= penalty

    def add_note(text):
        notes.append(text)

    # ----------------------
    # 1. Temperature
    # ----------------------
    if weather.temp_max >= 35:
        add_risk("Nắng nóng gay gắt", 25)
        add_note("Nên tránh hoạt động ngoài trời vào buổi trưa")
    elif weather.temp_max >= 30:
        add_risk("Trời nóng", 15)

    if weather.temp_min <= 12:
        add_risk("Trời rất lạnh", 20)
        add_note("Cần mặc đủ ấm, hạn chế ra ngoài sáng sớm")
    elif weather.temp_min <= 18:
        add_risk("Trời lạnh", 10)

    # ----------------------
    # 2. Humidity
    # ----------------------
    if weather.humidity > 70:
        add_risk("Độ ẩm cao", 10)
        add_note("Cảm giác oi ẩm, dễ mệt khi di chuyển")
    elif weather.humidity < 30:
        add_risk("Độ ẩm thấp", 10)
        add_note("Không khí khô, nên bổ sung nước")

    # ----------------------
    # 3. Rain
    # ----------------------
    if weather.rain_sum >= 30:
        add_risk("Mưa rất to", 40)
        add_note("Hạn chế tối đa các hoạt động ngoài trời")
    elif weather.rain_sum >= 15:
        add_risk("Mưa to", 30)
        add_note("Hoạt động ngoài trời bị ảnh hưởng nghiêm trọng")
    elif weather.rain_sum >= 5:
        add_risk("Mưa vừa", 15)
        add_note("Nên hạn chế các hoạt động ngoài trời")
    elif weather.rain_sum > 0:
        add_risk("Mưa nhẹ", 5)

    # ----------------------
    # 4. Cloud cover
    # ----------------------
    if weather.cloud_cover < 25:
        add_risk("Ít mây, nắng mạnh")
        if weather.temp_max >= 32:
            add_risk("Nắng gắt do ít mây che", 5)
            add_note("Cần che nắng khi tham quan ngoài trời")

    elif weather.cloud_cover <= 75:
        add_risk("Trời có mây")
        add_note("Ánh nắng dịu hơn, thuận lợi cho tham quan")

    else:  # > 75%
        add_risk("Nhiều mây, trời u ám", 5)
        add_note("Ít nắng, có khả năng thời tiết xấu")

        if weather.humidity >= 80:
            add_risk("Oi ẩm do mây dày", 5)
        if weather.temp_min <= 18:
            add_risk("Cảm giác lạnh do thiếu nắng", 5)

    # ----------------------
    # 5. Wind
    # ----------------------
    if weather.wind_speed > 25:
        add_risk("Gió mạnh", 15)
        add_note("Cần chú ý an toàn khi di chuyển ngoài trời")
    elif weather.wind_speed >= 16:
        add_risk("Gió khá mạnh", 10)

    # ======================================================
    # 6. GEO REGION – địa hình tự nhiên
    # ======================================================
    if weather.region == RegionType.coastal:
        if "Gió khá mạnh" in risks:
            add_risk("Biển động", 10)
        if "Gió mạnh" in risks:
            add_risk("Biển động mạnh", 10)
            add_note("Không an toàn cho các hoạt động trên biển")
        if weather.rain_sum >= 50 or weather.wind_speed >= 40:
            add_risk("Nguy cơ bão", 40)
            add_note("Nên hoãn các kế hoạch du lịch biển")

    elif weather.region == RegionType.highland:
        if weather.temp_min <= 12:
            add_risk("Nhiệt độ thấp vùng núi", 10)
        if weather.rain_sum >= 10:
            add_risk("Đường trơn trượt, sương mù", 10)
            add_note("Không an toàn cho leo núi, trekking")
        if weather.rain_sum >= 15:
            add_risk("Nguy cơ sạt lở đất", 30)
        if weather.rain_sum >= 40:
            add_risk("Nguy cơ lũ quét", 40)
            add_note("Tránh di chuyển qua khu vực đồi núi")

    # ======================================================
    # 7. AREA TYPE – nhân sinh
    # ======================================================
    if weather.area == AreaType.urban:
        if weather.temp_max >= 30 and weather.humidity >= 75:
            add_risk("Nóng ẩm đô thị", 15)
            add_note("Nên tránh di chuyển vào giờ cao điểm")
        if weather.rain_sum >= 60:
            add_risk("Nguy cơ lũ đô thị", 40)
            add_note("Hạn chế di chuyển không cần thiết")
        elif weather.rain_sum >= 40:
            add_risk("Ngập diện rộng", 30)
        elif weather.rain_sum >= 20:
            add_risk("Ngập cục bộ", 20)

    elif weather.area == AreaType.rural:
        if weather.rain_sum >= 10:
            add_risk("Đường sá khó đi do mưa", 15)
            add_note("Nên chủ động phương tiện và thời gian di chuyển")

    # ----------------------
    # 8. Comfort level
    # ----------------------
    comfort = (
        "rất dễ chịu" if score >= 85 else
        "dễ chịu"     if score >= 70 else
        "trung bình"  if score >= 50 else
        "khó chịu"    if score >= 30 else
        "nguy hiểm"
    )

    # ----------------------
    # 9. Outdoor friendliness
    # ----------------------
    excluded_risks = {
        "Mưa vừa", "Mưa to", "Mưa rất to",
        "Nắng nóng gay gắt", "Gió mạnh",
        "Nguy cơ sạt lở đất", "Nguy cơ lũ quét",
        "Nguy cơ bão", "Nguy cơ lũ đô thị"
    }

    is_outdoor_friendly = (
        comfort in {"rất dễ chịu", "dễ chịu"}
        and not set(risks) & excluded_risks
    )

    return TravelInsights(
        comfort_level=comfort,
        risks=sorted(set(risks)),
        travel_score=max(0, min(score, 100)),
        is_outdoor_friendly=is_outdoor_friendly,
        notes="; ".join(dict.fromkeys(notes)) if notes else None
    )
