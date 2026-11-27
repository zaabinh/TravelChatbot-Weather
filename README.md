# Weather Forecasting Module

Multi-model ML system for Vietnamese weather prediction using ensemble methods and feature engineering.

## Overview

- **6 weather predictions**: Temperature (min/max), rainfall, humidity, wind speed, weather code
- **63 Vietnamese locations** with 112K+ historical records
- **8 ML models** with voting ensemble (74.38% F1-Score)
- **Centralized data/model storage**: `ML_approach/data/` and `ML_approach/saved_models/`

## Pipeline

```
1. Data Generation          2. Feature Engineering      3. Model Training
   └─ data_generating.ipynb    └─ 42 engineered features  └─ 8 ML models
      (fetch from API)            (time, rolling, lags)     (regression + classification)
            ↓                            ↓                           ↓
      weather_vn_2125.csv          Feature vectors            Scaler + Model files
                                                                     ↓
4. Model Evaluation        5. Inference (API)
   └─ model_evaluation.ipynb  └─ main.py (FastAPI)
      (metrics, plots)            (7 endpoints for predictions)
```

## Quick Start

```bash
# 1. Install dependencies
pip install -r ML_approach/requirements.txt

# 2. Train a model (e.g., rainfall prediction)
jupyter notebook ML_approach/model_train/rain_sum_prediction.ipynb

# 3. Start API server
python ML_approach/main.py

# 4. Make predictions
curl http://localhost:8000/docs
```

## Project Structure

```
WeatherForecastingModule/
├── data/                                      # Raw datasets (root level)
│   ├── weather_vn_2125.csv                   # Main weather data (112K+ records)
│   └── geographical_information.csv           # Location info (63 Vietnamese cities)
│
├── data_exploring.ipynb                       # Data exploration notebook
├── data_generating.ipynb                      # Data fetching from Open-Meteo API
│
└── ML_approach/                               # Main ML pipeline & API
    ├── config.py                              # Configuration settings
    ├── main.py                                # FastAPI application (7 endpoints)
    ├── quick_test.py                          # Quick model testing script
    ├── test_service.py                        # Service-level tests
    ├── .env.example                           # Environment variables template
    ├── requirements.txt                       # Python dependencies
    │
    ├── data/                                  # Symlink to root data/
    ├── saved_models/                          # Trained models & scalers
    │   ├── scaler_*.pkl                       # Feature scalers (7 models)
    │   ├── model_*.pkl                        # Trained ML models (7 models)
    │   └── meta_*.pkl                         # Model metadata (7 models)
    │
    ├── schemas/                               # Pydantic data models
    │   ├── __init__.py
    │   └── request_response.py                # API request/response schemas
    │
    ├── services/                              # Business logic
    │   ├── __init__.py
    │   └── weather_service.py                 # ML inference logic (predictions)
    │
    ├── utils/                                 # Utility functions
    │   ├── __init__.py
    │   └── validation.py                      # Input validation
    │
    ├── document/                              # Documentation
    │   ├── API.md                             # API endpoint details
    │   ├── DATA.md                            # Dataset description
    │   ├── MODELS.md                          # Model specifications & performance
    │   └── RUNNING.md                         # Setup & execution guide
    │
    ├── model_train/                           # Individual model training notebooks
    │   ├── rain_sum_prediction.ipynb          # Rainfall regression (R² ≈ 0.9999)
    │   ├── temp_min_prediction.ipynb          # Min temperature regression
    │   ├── temp_max_prediction.ipynb          # Max temperature regression
    │   ├── temp_prediction.ipynb              # Average temperature regression
    │   ├── wind_speed_prediction.ipynb        # Wind speed regression
    │   ├── humidity_prediction.ipynb          # Humidity regression
    │   └── weather_code_classification.ipynb  # Weather classification (74.38% F1)
    │
    ├── test/                                  # Testing suite
    │   ├── verify_setup.py                    # Verify environment setup
    │   ├── test_api.py                        # API endpoint tests
    │   ├── test.ipynb                         # Manual testing notebook
    │   └── examples.py                        # Usage examples
    │
    ├── notebook_generating_scripts/           # Utilities for notebook generation
    │   ├── create_notebooks.py
    │   └── create_classification_notebook.py
    │
    ├── model_evaluation.ipynb                 # Comprehensive model evaluation
    └── README.md                              # ML_approach specific readme
```

## Models

| Model | Type | Target | Performance |
|-------|------|--------|-------------|
| XGBoost + RF + GB Ensemble | Classification | Weather Code | 74.38% F1-Score |
| Random Forest + XGBoost | Regression | Rainfall | R² ≈ 0.9999 |
| Random Forest + XGBoost | Regression | Temperature (Min/Max/Avg) | High R² |
| Random Forest + XGBoost | Regression | Humidity | High R² |
| Random Forest + XGBoost | Regression | Wind Speed | High R² |

## Key Features

- ✅ **Data Pipeline**: Fetch → Generate → Explore → Engineer
- ✅ **Feature Engineering**: 42 engineered features (time, rolling stats, lags, interactions)
- ✅ **Multi-Model Approach**: 8 algorithms with voting ensemble
- ✅ **FastAPI Server**: 7 prediction endpoints + auto-generated docs
- ✅ **Validated I/O**: Request validation + error handling
- ✅ **Centralized Storage**: All models/scalers in `ML_approach/saved_models/`

## Important Notes

- Data paths in notebooks use `../data/` and `../saved_models/` (relative to `model_train/` folder)
- All trained models saved to centralized `ML_approach/saved_models/` directory
- Weather classification uses class mapping for non-sequential codes (0,1,2,3,51,53,55,61,63,65)
- Root-level `data/` folder contains raw datasets used by all notebooks
- For detailed information, see documentation in `ML_approach/document/`

---

**Status**: ✅ Production Ready | **Version**: 1.0.0
