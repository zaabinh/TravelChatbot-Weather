def build_prompt(weather_data, insights):
    """
    Xây dựng prompt cho LLM để tạo tư vấn du lịch dựa trên dữ liệu thời tiết và insight.
    Ép đầu ra JSON nghiêm ngặt.
    """
    return f"""
    Bạn là một Trợ lý Thời tiết Du lịch sử dụng AI. Dựa trên dữ liệu thời tiết và các insight đã được suy luận sẵn dưới đây, hãy đưa ra tư vấn du lịch có cấu trúc.

    Dữ liệu Thời tiết:
    - Địa điểm: {weather_data.location}
    - Ngày: {weather_data.date}
    - Thời tiết: {weather_data.weather}
    - Nhiệt độ: {weather_data.temp}°C (cao nhất {weather_data.temp_max}°C, thấp nhất {weather_data.temp_min}°C)
    - Độ ẩm: {weather_data.humidity}%
    - Lượng mưa: {weather_data.rain_sum}mm
    - Tốc độ gió: {weather_data.wind_speed} m/s

    Insight đã suy luận:
    - Mức độ thoải mái: {insights['comfort_level']}
    - Rủi ro: {', '.join(insights['risks']) if insights['risks'] else 'Không có'}

    Yêu cầu:
    - KHÔNG tự suy luận logic thời tiết; CHỈ sử dụng dữ liệu và insight đã cung cấp.
    - Đưa ra tư vấn phù hợp cho hoạt động du lịch.
    - CHỈ xuất ra JSON hợp lệ, KHÔNG markdown, KHÔNG giải thích, KHÔNG thêm văn bản bên ngoài.

    Cấu trúc JSON BẮT BUỘC:
    {{
      "summary": "Chuỗi mô tả ngắn gọn về thời tiết",
      "comfort_level": "comfortable/moderate/uncomfortable",
      "risks": ["danh sách rủi ro"],
      "outfit_suggestion": "gợi ý trang phục",
      "recommended_activities": ["danh sách hoạt động nên làm"],
      "avoid_activities": ["danh sách hoạt động nên tránh"],
      "travel_tips": ["danh sách mẹo du lịch"]
    }}
"""

