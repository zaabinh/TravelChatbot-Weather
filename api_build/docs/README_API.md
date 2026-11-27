# Weather Forecasting API - Backend System

Comprehensive FastAPI backend for weather forecasting and travel recommendation services. Integrates machine learning models with travel advisory services.

## Overview

This backend provides:
- **Weather Prediction**: 7-day forecasts using 49 pre-trained ML models
- **Weather Insights**: Analysis of weather conditions with comfort and risk assessment
- **Travel Advice**: Personalized travel recommendations based on weather
- **LLM Integration**: AI-generated recommendations using OpenAI or Ollama

## Features

### 1. Weather Prediction Service
- Predictions for all 7 weather variables (temp, humidity, rainfall, wind speed, cloud cover, etc.)
- Coverage of all 63 Vietnamese provinces
- 7 climate-specific models per variable
- Metadata-driven feature engineering
- Bounds validation for output values

### 2. Weather Insights Engine
- Comfort level assessment (very comfortable to dangerous)
- Risk identification (rainfall, wind, temperature extremes)
- Activity suitability scoring
- Travel recommendation based on conditions

### 3. Travel Advice Generator
- Region-specific activity recommendations
- Activity restriction based on weather risks
- Outfit suggestions
- Practical travel tips

### 4. Integrated Travel Recommendation
- Combines weather, insights, and advice
- Optional LLM-generated recommendations
- Comprehensive travel planning support

## API Endpoints

### Health & Info
```
GET  /                          - Root endpoint with service info
GET  /health                    - Health check
GET  /locations                 - List all available locations
GET  /date_range                - Valid prediction date range
GET  /models_info               - Information about trained models
```

### Weather Prediction
```
POST /predict                   - Single location forecast
POST /predict_all_locations     - All 63 locations forecast
```

### Analysis & Recommendations
```
POST /insights                  - Weather analysis and risk assessment
POST /advice                    - Travel recommendations
POST /recommendation            - Complete travel package (weather + insights + advice + LLM)
```

## Installation

### Prerequisites
- Python 3.8+
- pip

### Setup

1. **Install dependencies:**
```bash
cd api_build
pip install -r requirements.txt
```

2. **Create environment configuration** (optional):
```bash
cat > .env << EOF
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=False
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8000
MODELS_DIR=saved_models
METADATA_DIR=metadata
LOG_LEVEL=INFO
ENABLE_LLM_FEATURES=true
OLLAMA_HOST=http://localhost:11434
OPENAI_API_KEY=your_key_here
EOF
```

3. **Verify model files:**
```bash
# Check if models exist
ls -la app/saved_models/
# Check if metadata exists
ls -la app/metadata/
```

## Running the Server

### Development Mode
```bash
cd api_build/app
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Production Mode
```bash
cd api_build/app
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Using the Script
```bash
cd api_build
python run_api.py
```

The API will be available at:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API Usage Examples

### 1. Single Location Forecast
```bash
curl -X POST "http://localhost:8000/predict?date=2025-02-15&location=Ha%20Noi"
```

Response:
```json
{
  "status": "success",
  "data": {
    "location": "Ha Noi",
    "datetime": "2025-02-15",
    "region": "lowland",
    "area": "urban",
    "temp": 22.5,
    "temp_max": 28.3,
    "temp_min": 18.1,
    "humidity": 65,
    "rain_sum": 0.0,
    "wind_speed": 3.2,
    "cloud_cover": 45
  },
  "timestamp": "2025-01-17T10:30:00"
}
```

### 2. Weather Insights
```bash
curl -X POST "http://localhost:8000/insights?date=2025-02-15&location=Ha%20Noi"
```

Response:
```json
{
  "status": "success",
  "data": {
    "comfort_level": "dễ chịu",
    "risks": [],
    "travel_suitability": 0.85,
    "recommendation": "Thích hợp cho du lịch",
    "key_metrics": {...}
  },
  "timestamp": "2025-01-17T10:30:00"
}
```

### 3. Travel Advice
```bash
curl -X POST "http://localhost:8000/advice?date=2025-02-15&location=Ha%20Noi"
```

Response:
```json
{
  "status": "success",
  "data": {
    "summary": "Thời tiết khá thuận lợi cho du lịch.",
    "comfort_level": "dễ chịu",
    "risks": [],
    "outfit_suggestion": "Áo chủ yếu nhẹ, có thể mang thêm áo khoác nhẹ",
    "recommended_activities": [...],
    "avoid_activities": [],
    "travel_tips": [...]
  },
  "timestamp": "2025-01-17T10:30:00"
}
```

### 4. Complete Recommendation
```bash
curl -X POST "http://localhost:8000/recommendation?date=2025-02-15&location=Ha%20Noi&include_llm=true"
```

Response includes weather, insights, advice, and LLM-generated recommendations.

### 5. Batch Prediction (All Locations)
```bash
curl -X POST "http://localhost:8000/predict_all_locations?date=2025-02-15"
```

### 6. Get Available Locations
```bash
curl "http://localhost:8000/locations"
```

### 7. Get Date Range
```bash
curl "http://localhost:8000/date_range"
```

## Project Structure

```
api_build/
├── app/
│   ├── main.py                      # FastAPI application (NEW)
│   ├── config.py                    # Configuration (NEW)
│   ├── test_app.py                  # Backend tests
│   ├── test_services.py             # Service tests
│   │
│   ├── schemas/
│   │   ├── weather.py               # WeatherData, RegionType, AreaType
│   │   ├── insights.py              # TravelInsights
│   │   └── response.py              # TravelAdvice
│   │
│   ├── services/
│   │   ├── date_predict_service.py  # Weather prediction (production)
│   │   ├── insight_engine.py        # Insights generation
│   │   ├── advice_generator.py      # Travel advice
│   │   ├── location_resolver.py     # Location mapping
│   │   ├── prompt_builder.py        # LLM prompt construction
│   │   ├── travel_pipeline.py       # End-to-end pipeline
│   │   ├── ollama_client.py         # Ollama integration
│   │   └── openai_client.py         # OpenAI integration
│   │
│   ├── utils/
│   │   ├── json_guard.py            # JSON safety utilities
│   │   └── __pycache__/
│   │
│   ├── saved_models/                # 49 trained models (7 zones × 7 targets)
│   ├── metadata/                    # 49 metadata files with feature specs
│   ├── data/                        # Reference data
│   └── __pycache__/
│
├── requirements.txt                 # Dependencies
├── README.md                        # This file
└── test.ipynb                       # Test notebook
```

## Models Information

### Trained Models: 49 Total
- **Climate Zones**: 7
  - Red River Delta
  - Northeast
  - Northwest
  - North Central
  - Central Highlands
  - South Central Coast
  - Southern

- **Weather Targets**: 7
  - Temperature (°C)
  - Max Temperature (°C)
  - Min Temperature (°C)
  - Humidity (%)
  - Rainfall (mm)
  - Wind Speed (m/s)
  - Cloud Cover (%)

### Model Performance
- Models: SVR, Ridge Regression
- Preprocessing: StandardScaler
- Training Data: 114,660 weather records (2011-2024)
- Feature Engineering: 11-20 features per target (historical aggregation)

## Feature Engineering

Each model uses dynamically generated features including:
- **Historical aggregation** (1d, 3d, 7d means, maximums, minimums)
- **Temporal features** (day of year, month, season)
- **Lag features** (previous day values)
- **Trend features** (moving averages)

Feature sets are automatically loaded from metadata files during prediction.

## Error Handling

### Standard Error Responses

**400 Bad Request** - Invalid input:
```json
{
  "status": "error",
  "message": "Invalid date format. Use YYYY-MM-DD",
  "timestamp": "2025-01-17T10:30:00"
}
```

**404 Not Found** - Location not available:
```json
{
  "status": "error",
  "message": "Location 'Unknown Place' not found in available locations",
  "timestamp": "2025-01-17T10:30:00"
}
```

**503 Service Unavailable** - Model loading error:
```json
{
  "status": "error",
  "message": "Required model files not found",
  "timestamp": "2025-01-17T10:30:00"
}
```

## Testing

### Run Tests
```bash
cd api_build
pytest app/test_app.py -v
pytest app/test_services.py -v
```

### Test Individual Endpoint
```bash
# Start server in another terminal
python app/main.py

# Test prediction
curl -X POST "http://localhost:8000/predict?date=2025-01-20&location=Ho%20Chi%20Minh"
```

## Performance Considerations

- **Prediction Latency**: ~100-200ms per location
- **Batch Processing**: All 63 locations in ~10 seconds
- **Memory Usage**: ~500MB (model caching)
- **Concurrent Requests**: Support for 100+ simultaneous requests

## Configuration via Environment Variables

```bash
# Server
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=False

# CORS
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8000

# Models
MODELS_DIR=saved_models
METADATA_DIR=metadata

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/api.log

# LLM Features
ENABLE_LLM_FEATURES=true
OLLAMA_HOST=http://localhost:11434
OPENAI_API_KEY=sk-...
```

## Troubleshooting

### Models Not Found
```
Error: Model files not found in saved_models/
Solution: Ensure saved_models/ directory contains 49 model files
```

### Metadata Missing
```
Error: Metadata file not found for location X
Solution: Run regenerate_metadata.py in parent directory to regenerate metadata
```

### Service Initialization Failed
```
Error: Failed to initialize weather prediction service
Solution: Check logs for detailed error, verify all dependencies installed
```

### Port Already in Use
```
Error: Address already in use
Solution: Kill process on port 8000 or use different port:
  python main.py --port 8001
```

## Deployment

### Docker (Optional)
```bash
docker build -t weather-api .
docker run -p 8000:8000 weather-api
```

### Production Checklist
- [ ] Set DEBUG=False
- [ ] Configure ALLOWED_ORIGINS with your domains
- [ ] Set up logging to file
- [ ] Use uvicorn with multiple workers
- [ ] Configure HTTPS/TLS
- [ ] Set up monitoring and alerts
- [ ] Configure rate limiting
- [ ] Set up caching layer (Redis)

## Documentation

- **Swagger UI**: http://localhost:8000/docs - Interactive API documentation
- **ReDoc**: http://localhost:8000/redoc - Alternative API documentation
- **API Quick Reference**: See API_QUICK_REFERENCE.md
- **Integration Guide**: See INTEGRATION_GUIDE.md

## Support & Issues

For issues or questions:
1. Check logs: `tail -f logs/api.log`
2. Review error responses for detailed messages
3. Check API documentation at `/docs`
4. Verify all services are initialized at `/health`

## License

Part of CS311 Travel Chatbot Weather Forecasting Module

## Authors

- Weather Model Development: Data Science Team
- Backend API: Engineering Team
- Travel Recommendation Engine: ML Team
