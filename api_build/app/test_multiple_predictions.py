#!/usr/bin/env python
"""Test the prediction service with multiple locations and dates"""

from services.date_predict_service import predict

test_cases = [
    (f"2026-01-{i}", "Lâm Đồng") for i in range(1, 15)
]

print("\nWEATHER PREDICTION SERVICE - COMPREHENSIVE TEST")
print("=" * 80)

successful = 0
failed = 0

for date, location in test_cases:
    try:
        result = predict(date, location)
        print("""\n[OK] {} | {} | Region: {} | Area: {}
[PREDICTION] Temp: {:.1f}C | Temp Range: ({:.1f}, {:.1f}) | Rain: {:.1f}mm | Humidity: {:.1f}% | Wind: {:.1f}km/h | Cloud: {:.1f}%""".format(location, date, result.region, result.area, result.temp, result.temp_min, result.temp_max, result.rain_sum, result.humidity, result.wind_speed, result.cloud_cover))
        successful += 1
    except Exception as e:
        print("[ERROR] {} | {} | {}".format(location, date, str(e)))
        failed += 1

print("=" * 80)
print("Results: {} successful, {} failed\n".format(successful, failed))
