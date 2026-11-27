import sys
sys.path.insert(0, "app")

from schemas.weather import WeatherData
from services.insight_engine import generate_insights
from services.advice_generator import generate_travel_advice
from rich import print as rprint


def run_testcase(case_id: int, weather_data: WeatherData):
    print(f"\n{'='*20} TEST CASE {case_id} {'='*20}")
    rprint(weather_data)
    insights = generate_insights(weather_data)
    rprint("[bold green]Insights:[/bold green]", insights)
    advice = generate_travel_advice(weather_data, insights)
    rprint("[bold green]Advice:[/bold green]", advice)


def main():
    testcases = [

    # ================= COASTAL =================
    WeatherData(
        location="Nha Trang",
        region="coastal",
        area_type="rural",
        datetime="2023-06-10",
        weather="Sunny",
        temp=28, temp_max=31, temp_min=25,
        humidity=65,
        rain_sum=0,
        wind_speed=10
    ),

    WeatherData(
        location="Phan Thiết",
        region="coastal",
        area_type="rural",
        datetime="2023-12-05",
        weather="Windy",
        temp=27, temp_max=29, temp_min=24,
        humidity=60,
        rain_sum=0,
        wind_speed=32
    ),

    WeatherData(
        location="Đà Nẵng",
        region="coastal",
        area_type="urban",
        datetime="2023-10-15",
        weather="Rainy",
        temp=25, temp_max=27, temp_min=23,
        humidity=85,
        rain_sum=25,
        wind_speed=22
    ),

    WeatherData(
        location="Quy Nhơn",
        region="coastal",
        area_type="rural",
        datetime="2023-11-01",
        weather="Heavy Rain",
        temp=24, temp_max=26, temp_min=22,
        humidity=90,
        rain_sum=60,
        wind_speed=35
    ),

    WeatherData(
        location="Vũng Tàu",
        region="coastal",
        area_type="rural",
        datetime="2023-05-20",
        weather="Sunny",
        temp=35, temp_max=38, temp_min=30,
        humidity=75,
        rain_sum=0,
        wind_speed=15
    ),

    # ================= HIGHLAND =================
    WeatherData(
        location="Sa Pa",
        region="highland",
        area_type="rural",
        datetime="2023-03-15",
        weather="Clear",
        temp=18, temp_max=22, temp_min=14,
        humidity=70,
        rain_sum=0,
        wind_speed=8
    ),

    WeatherData(
        location="Đà Lạt",
        region="highland",
        area_type="urban",
        datetime="2023-01-10",
        weather="Fog",
        temp=16, temp_max=18, temp_min=13,
        humidity=95,
        rain_sum=0,
        wind_speed=5
    ),

    WeatherData(
        location="Mộc Châu",
        region="highland",
        area_type="rural",
        datetime="2023-09-01",
        weather="Light Rain",
        temp=20, temp_max=23, temp_min=17,
        humidity=85,
        rain_sum=8,
        wind_speed=10
    ),

    WeatherData(
        location="Hà Giang",
        region="highland",
        area_type="rural",
        datetime="2023-08-20",
        weather="Heavy Rain",
        temp=22, temp_max=24, temp_min=19,
        humidity=95,
        rain_sum=80,
        wind_speed=18
    ),

    WeatherData(
        location="Fansipan",
        region="highland",
        area_type="rural",
        datetime="2023-12-01",
        weather="Windy",
        temp=5, temp_max=7, temp_min=2,
        humidity=80,
        rain_sum=0,
        wind_speed=40
    ),

    # ================= LOWLAND + URBAN =================
    WeatherData(
        location="Hà Nội",
        region="lowland",
        area_type="urban",
        datetime="2023-10-10",
        weather="Sunny",
        temp=26, temp_max=29, temp_min=23,
        humidity=65,
        rain_sum=0,
        wind_speed=8
    ),

    WeatherData(
        location="Huế",
        region="lowland",
        area_type="urban",
        datetime="2023-09-05",
        weather="Rain",
        temp=25, temp_max=27, temp_min=22,
        humidity=85,
        rain_sum=12,
        wind_speed=10
    ),

    WeatherData(
        location="TP.HCM",
        region="lowland",
        area_type="urban",
        datetime="2023-10-01",
        weather="Heavy Rain",
        temp=27, temp_max=30, temp_min=25,
        humidity=90,
        rain_sum=70,
        wind_speed=15
    ),

    WeatherData(
        location="Cần Thơ",
        region="lowland",
        area_type="urban",
        datetime="2023-04-20",
        weather="Sunny",
        temp=37, temp_max=40, temp_min=33,
        humidity=70,
        rain_sum=0,
        wind_speed=5
    ),

    WeatherData(
        location="Hải Phòng",
        region="coastal",
        area_type="urban",
        datetime="2023-02-10",
        weather="Windy",
        temp=20, temp_max=22, temp_min=18,
        humidity=60,
        rain_sum=0,
        wind_speed=30
    ),
]


    for idx, tc in enumerate(testcases, start=1):
        run_testcase(idx, tc)


if __name__ == "__main__":
    main()
