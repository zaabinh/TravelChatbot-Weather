"""Constants shared by training and serving."""
TARGETS = ["temp", "temp_min", "temp_max", "humidity", "rain_sum", "wind_speed", "cloud_cover"]
UNITS = {"temp": "°C", "temp_min": "°C", "temp_max": "°C", "humidity": "%",
         "rain_sum": "mm", "wind_speed": "km/h", "cloud_cover": "%"}
# Open-Meteo archive daily variable -> target (wind is the DAILY MAX 10 m wind in km/h).
OPEN_METEO_DAILY_VARS = {
    "temperature_2m_mean": "temp", "temperature_2m_min": "temp_min", "temperature_2m_max": "temp_max",
    "relative_humidity_2m_mean": "humidity", "rain_sum": "rain_sum",
    "wind_speed_10m_max": "wind_speed", "cloud_cover_mean": "cloud_cover",
}
MAX_HORIZON = 7
# Longest lookback used by features: 30-day rain mean (rows d-30..d-1).
REQUIRED_HISTORY_DAYS = 30
TERRAINS = ["lowland", "coastal", "highland"]
CLIMATE_ZONES = ["central_highlands", "north_central", "northeast", "northwest",
                 "red_river_delta", "south_central_coast", "southern"]
