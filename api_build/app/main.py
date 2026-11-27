"""
Weather Forecasting API Backend

Comprehensive FastAPI backend integrating all weather forecasting and travel recommendation services.
Provides endpoints for weather prediction, insights generation, and travel advice.
"""

import logging
from datetime import datetime
from typing import List, Optional, Dict, Any
from fastapi import FastAPI, HTTPException, Query, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import uvicorn

# =====================================================
# Schemas
# =====================================================
from schemas.weather import WeatherData, RegionType, AreaType
from schemas.response import TravelAdvice
from schemas.insights import TravelInsights

# =====================================================
# Services
# =====================================================
from services.date_predict_service import (
    WeatherPredictionService,
    get_service as get_prediction_service
)
from services.insight_engine import generate_insights
from services.advice_generator import generate_travel_advice
from services.location_resolver import resolve_location
from services.prompt_builder import build_prompt
from services.travel_pipeline import get_travel_advice

# =====================================================
# Configure Logging
# =====================================================
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# =====================================================
# FastAPI Application Setup
# =====================================================
app = FastAPI(
    title="Weather Forecasting API",
    description="Comprehensive weather forecasting and travel recommendation service",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure with specific domains in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =====================================================
# Response Models
# =====================================================
class PredictionResponse(BaseModel):
    """Response model for weather prediction"""
    status: str
    message: Optional[str] = None
    data: Optional[WeatherData] = None
    timestamp: str


class InsightResponse(BaseModel):
    """Response model for weather insights"""
    status: str
    message: Optional[str] = None
    data: Optional[TravelInsights] = None
    timestamp: str


class AdviceResponse(BaseModel):
    """Response model for travel advice"""
    status: str
    message: Optional[str] = None
    data: Optional[TravelAdvice] = None
    timestamp: str


class FullRecommendationResponse(BaseModel):
    """Response model for complete travel recommendation"""
    status: str
    message: Optional[str] = None
    data: Optional[Dict[str, Any]] = None
    timestamp: str


# =====================================================
# Global Service Instances
# =====================================================
_weather_service: Optional[WeatherPredictionService] = None


def get_weather_service() -> WeatherPredictionService:
    """Get or initialize the weather prediction service"""
    global _weather_service
    if _weather_service is None:
        try:
            _weather_service = get_prediction_service()
            logger.info("Weather prediction service initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize weather prediction service: {e}")
            raise
    return _weather_service


# =====================================================
# Health Check Endpoint
# =====================================================
@app.get("/health", tags=["System"])
async def health_check():
    """Check API health and service availability"""
    try:
        service = get_weather_service()
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "status": "healthy",
                "message": "All services operational",
                "timestamp": datetime.now().isoformat()
            }
        )
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "status": "unhealthy",
                "message": str(e),
                "timestamp": datetime.now().isoformat()
            }
        )


# =====================================================
# Weather Prediction Endpoints
# =====================================================
@app.get("/predict", response_model=PredictionResponse, tags=["Weather Prediction"])
async def predict_weather(
    date: str = Query(..., description="Forecast date (YYYY-MM-DD)"),
    location: str = Query(..., description="Location name")
):
    """
    Get weather prediction for a specific date and location.
    
    Args:
        date: Forecast date in YYYY-MM-DD format
        location: Location name (province or city)
    
    Returns:
        Weather prediction with all 7 targets (temp, temp_max, temp_min, humidity, rain_sum, wind_speed, cloud_cover)
    """
    try:
        # Validate date format
        try:
            forecast_date = datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid date format. Use YYYY-MM-DD"
            )
        
        # Get weather service and predict
        service = get_weather_service()
        weather = service.predict(date, location)
        
        logger.info(f"Prediction generated for {location} on {date}")
        
        return PredictionResponse(
            status="success",
            data=weather,
            timestamp=datetime.now().isoformat()
        )
        
    except HTTPException:
        raise
    except ValueError as e:
        logger.warning(f"Validation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except FileNotFoundError as e:
        logger.error(f"Model not found: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Required model files not found"
        )
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@app.post("/predict_all_locations", tags=["Weather Prediction"])
async def predict_all_locations(
    date: str = Query(..., description="Forecast date (YYYY-MM-DD)")
):
    """
    Get weather predictions for all 63 Vietnamese locations on a specific date.
    
    Args:
        date: Forecast date in YYYY-MM-DD format
    
    Returns:
        Dictionary mapping location names to their weather predictions
    """
    try:
        # Validate date format
        try:
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid date format. Use YYYY-MM-DD"
            )
        
        service = get_weather_service()
        
        # Get all available locations
        locations = service.model_registry.get_all_locations()
        
        # Predict for each location
        predictions = {}
        errors = {}
        
        for location in locations:
            try:
                weather = service.predict(date, location)
                predictions[location] = weather.dict()
            except Exception as e:
                errors[location] = str(e)
        
        logger.info(f"Batch predictions completed for {len(predictions)} locations on {date}")
        
        return {
            "status": "success",
            "total_locations": len(locations),
            "successful_predictions": len(predictions),
            "failed_predictions": len(errors),
            "predictions": predictions,
            "errors": errors if errors else None,
            "timestamp": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Batch prediction error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


# =====================================================
# Weather Insights Endpoints
# =====================================================
@app.get("/insights", response_model=InsightResponse, tags=["Weather Insights"])
async def get_weather_insights(
    date: str = Query(..., description="Forecast date (YYYY-MM-DD)"),
    location: str = Query(..., description="Location name")
):
    """
    Generate weather insights for a specific date and location.
    
    Analyzes weather conditions and provides:
    - Comfort level assessment
    - Risk identification
    - Travel suitability score
    - Activity recommendations
    
    Args:
        date: Forecast date in YYYY-MM-DD format
        location: Location name
    
    Returns:
        Travel insights including comfort level, risks, and recommendations
    """
    try:
        # Get weather prediction first
        service = get_weather_service()
        weather = service.predict(date, location)
        
        # Generate insights from weather data
        insights = generate_insights(weather)
        
        logger.info(f"Insights generated for {location} on {date}")
        
        return InsightResponse(
            status="success",
            data=insights,
            timestamp=datetime.now().isoformat()
        )
        
    except HTTPException:
        raise
    except ValueError as e:
        logger.warning(f"Validation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Insights generation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


# =====================================================
# Travel Advice Endpoints
# =====================================================
@app.get("/advice", response_model=AdviceResponse, tags=["Travel Advice"])
async def get_travel_advice(
    date: str = Query(..., description="Forecast date (YYYY-MM-DD)"),
    location: str = Query(..., description="Location name")
):
    """
    Generate travel advice based on weather forecast.
    
    Provides:
    - Comfort level assessment
    - Risk warnings
    - Outfit suggestions
    - Recommended activities
    - Activities to avoid
    - Travel tips
    
    Args:
        date: Forecast date in YYYY-MM-DD format
        location: Location name
    
    Returns:
        Comprehensive travel advice
    """
    try:
        # Get weather and insights
        service = get_weather_service()
        weather = service.predict(date, location)
        insights = generate_insights(weather)
        
        # Generate travel advice
        advice = generate_travel_advice(weather, insights)
        
        logger.info(f"Travel advice generated for {location} on {date}")
        
        return AdviceResponse(
            status="success",
            data=advice,
            timestamp=datetime.now().isoformat()
        )
        
    except HTTPException:
        raise
    except ValueError as e:
        logger.warning(f"Validation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Travel advice generation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


# =====================================================
# Integrated Travel Recommendation Endpoint
# =====================================================
@app.post("/recommendation", response_model=FullRecommendationResponse, tags=["Travel Recommendation"])
async def get_full_recommendation(
    date: str = Query(..., description="Forecast date (YYYY-MM-DD)"),
    location: str = Query(..., description="Location name"),
    include_llm: bool = Query(False, description="Include LLM-generated recommendations")
):
    """
    Generate comprehensive travel recommendation integrating all services.
    
    Combines:
    - Weather prediction
    - Insights analysis
    - Travel advice
    - Optional LLM-generated recommendations
    
    Args:
        date: Forecast date in YYYY-MM-DD format
        location: Location name
        include_llm: Whether to include LLM-generated recommendations
    
    Returns:
        Complete travel recommendation package
    """
    try:
        # Get weather prediction
        service = get_weather_service()
        weather = service.predict(date, location)
        
        # Generate insights
        insights = generate_insights(weather)
        
        # Generate advice
        advice = generate_travel_advice(weather, insights)
        
        # Build response
        response_data = {
            "weather": weather.dict(),
            "insights": insights.dict(),
            "advice": advice.dict()
        }
        
        # Optional: Add LLM recommendations
        if include_llm:
            try:
                llm_recommendation = get_travel_advice(
                    weather=weather,
                    insights=insights,
                    advice=advice
                )
                response_data["llm_recommendation"] = llm_recommendation
            except Exception as e:
                logger.warning(f"LLM recommendation generation failed: {e}")
                response_data["llm_recommendation"] = None
        
        logger.info(f"Full recommendation generated for {location} on {date}")
        
        return FullRecommendationResponse(
            status="success",
            data=response_data,
            timestamp=datetime.now().isoformat()
        )
        
    except HTTPException:
        raise
    except ValueError as e:
        logger.warning(f"Validation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Recommendation generation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


# =====================================================
# Information Endpoints
# =====================================================
@app.get("/locations", tags=["Information"])
async def get_available_locations():
    """
    Get list of all available locations for prediction.
    
    Returns all 63 Vietnamese provinces organized by region.
    """
    try:
        service = get_weather_service()
        locations = service.model_registry.get_all_locations()
        
        # Organize locations by region
        locations_by_region = {}
        for location in locations:
            try:
                resolved = resolve_location(location)
                region = resolved.get("region", "unknown")
                if region not in locations_by_region:
                    locations_by_region[region] = []
                locations_by_region[region].append({
                    "name": location,
                    "latitude": resolved.get("latitude"),
                    "longitude": resolved.get("longitude")
                })
            except:
                if "other" not in locations_by_region:
                    locations_by_region["other"] = []
                locations_by_region["other"].append({"name": location})
        
        return {
            "status": "success",
            "total_locations": len(locations),
            "locations_by_region": locations_by_region,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to retrieve locations: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@app.get("/date_range", tags=["Information"])
async def get_date_range():
    """
    Get valid date range for predictions.
    
    Returns the earliest and latest dates for which predictions can be made.
    """
    return {
        "status": "success",
        "min_date": "2021-01-01",
        "max_date": "2025-11-30",
        "note": "Predictions can be made for dates within this range",
        "timestamp": datetime.now().isoformat()
    }


@app.get("/models_info", tags=["Information"])
async def get_models_info():
    """
    Get information about trained models and their performance metrics.
    
    Returns details about all 49 models (7 climate zones × 7 weather targets).
    """
    try:
        service = get_weather_service()
        
        # Get model information from metadata
        models_info = {
            "total_models": 49,
            "climate_zones": 7,
            "weather_targets": 7,
            "targets": [
                "temperature_celsius",
                "temperature_max_celsius",
                "temperature_min_celsius",
                "humidity_percent",
                "rain_sum_mm",
                "wind_speed_ms",
                "cloud_cover_percent"
            ],
            "climate_zones": [
                "red_river_delta",
                "northeast",
                "northwest",
                "north_central",
                "central_highlands",
                "south_central_coast",
                "southern"
            ],
            "timestamp": datetime.now().isoformat()
        }
        
        return {
            "status": "success",
            "data": models_info,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to retrieve models info: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


# =====================================================
# Error Handlers
# =====================================================
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Handle HTTP exceptions"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "status": "error",
            "message": exc.detail,
            "timestamp": datetime.now().isoformat()
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle general exceptions"""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "status": "error",
            "message": "Internal server error",
            "timestamp": datetime.now().isoformat()
        }
    )


# =====================================================
# Startup/Shutdown Events
# =====================================================
@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    try:
        logger.info("Starting Weather Forecasting API...")
        service = get_weather_service()
        logger.info("✓ Weather prediction service initialized")
        logger.info("✓ All services ready")
    except Exception as e:
        logger.error(f"Startup failed: {e}")
        raise


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("Shutting down Weather Forecasting API...")


# =====================================================
# Root Endpoint
# =====================================================
@app.get("/", tags=["Root"])
async def root():
    """API root endpoint with service information"""
    return {
        "service": "Weather Forecasting & Travel Recommendation API",
        "version": "1.0.0",
        "status": "operational",
        "endpoints": {
            "health": "/health",
            "prediction": "/predict",
            "batch_prediction": "/predict_all_locations",
            "insights": "/insights",
            "advice": "/advice",
            "recommendation": "/recommendation",
            "locations": "/locations",
            "date_range": "/date_range",
            "models_info": "/models_info"
        },
        "documentation": {
            "swagger": "/docs",
            "redoc": "/redoc"
        },
        "timestamp": datetime.now().isoformat()
    }


# =====================================================
# Main Entry Point
# =====================================================
if __name__ == "__main__":
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )
