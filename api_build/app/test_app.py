import requests
import json

# Assuming the app is running on localhost:8000
BASE_URL = "http://localhost:8000"

# Sample weather data
weather_data = {
    "location": "TP. Hồ Chí Minh",
    "date": "2023-10-01",
    "weather": "Sunny",
    "temp": 25.0,
    "temp_max": 30.0,
    "temp_min": 20.0,
    "humidity": 60.0,
    "rain_sum": 0.0,
    "wind_speed": 5.0
}

print("Testing /analyze-weather endpoint...")
try:
    response = requests.post(f"{BASE_URL}/analyze-weather", json=weather_data, timeout=60)
    if response.status_code == 200:
        result = response.json()
        print("Success! Response:", json.dumps(result, indent=2))
    else:
        print(f"Error: {response.status_code} - {response.text}")
except requests.exceptions.RequestException as e:
    print(f"Request failed: {e}")
    print("Make sure the app is running with 'uvicorn app.main:app --reload'")
