"""
Backend configuration and settings
"""
from typing import List
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# =====================================================
# Server Configuration
# =====================================================
HOST = os.getenv("API_HOST", "0.0.0.0")
PORT = int(os.getenv("API_PORT", 8000))
DEBUG = os.getenv("DEBUG", "False").lower() == "true"

# =====================================================
# CORS Configuration
# =====================================================
ALLOWED_ORIGINS = os.getenv(
    "ALLOWED_ORIGINS",
    "http://localhost:3000,http://localhost:8000,http://localhost:5000"
).split(",")

# =====================================================
# Model Configuration
# =====================================================
MODELS_DIR = os.getenv("MODELS_DIR", "saved_models")
METADATA_DIR = os.getenv("METADATA_DIR", "metadata")

# =====================================================
# Logging Configuration
# =====================================================
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = os.getenv("LOG_FILE", "logs/api.log")

# =====================================================
# Prediction Configuration
# =====================================================
MIN_PREDICTION_DATE = "2021-01-01"
MAX_PREDICTION_DATE = "2025-11-30"

# Weather variables
WEATHER_TARGETS = [
    "temp",
    "temp_max",
    "temp_min",
    "humidity",
    "rain_sum",
    "wind_speed",
    "cloud_cover"
]

# Climate zones
CLIMATE_ZONES = [
    "red_river_delta",
    "northeast",
    "northwest",
    "north_central",
    "central_highlands",
    "south_central_coast",
    "southern"
]

# =====================================================
# Feature Configuration
# =====================================================
# Features per target (will be loaded from metadata)
FEATURE_SETS = {
    # Will be dynamically populated from metadata files
}

# =====================================================
# Validation Configuration
# =====================================================
TEMPERATURE_MIN = -10.0
TEMPERATURE_MAX = 50.0
HUMIDITY_MIN = 0
HUMIDITY_MAX = 100
RAINFALL_MIN = 0.0
RAINFALL_MAX = 500.0
WIND_SPEED_MIN = 0.0
WIND_SPEED_MAX = 100.0
CLOUD_COVER_MIN = 0
CLOUD_COVER_MAX = 100

# =====================================================
# Service Configuration
# =====================================================
ENABLE_LLM_FEATURES = os.getenv("ENABLE_LLM_FEATURES", "true").lower() == "true"
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

# =====================================================
# Cache Configuration
# =====================================================
ENABLE_CACHE = os.getenv("ENABLE_CACHE", "true").lower() == "true"
CACHE_TTL = int(os.getenv("CACHE_TTL", 3600))  # 1 hour

print(f"✓ Configuration loaded from environment")
print(f"  Host: {HOST}:{PORT}")
print(f"  Debug: {DEBUG}")
print(f"  Models dir: {MODELS_DIR}")
print(f"  Allowed origins: {len(ALLOWED_ORIGINS)} sources")
