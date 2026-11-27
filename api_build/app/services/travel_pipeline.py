"""
Travel Advisory Pipeline Service
=================================

Production-grade orchestration service that connects:
    1. Date normalization
    2. Location resolution
    3. Weather prediction
    4. Insight extraction
    5. Travel advice generation

Author: Backend Engineering Team
Version: 1.0.0
"""

import logging
from utils.date_normalizer import normalize_date
from services.location_resolver import resolve_location, LocationMetadata
from services.date_predict_service import predict as predict_weather
from services.insight_engine import generate_insights
from services.advice_generator import generate_travel_advice
from schemas.response import TravelAdvice
from schemas.weather import WeatherData
from schemas.insights import TravelInsights

logger = logging.getLogger(__name__)


class TravelPipeline:
    """Orchestrates weather prediction → insights → advice flow"""
    
    @staticmethod
    def get_travel_advice(
        location: str,
        date: str,
        verbose: bool = False
    ) -> TravelAdvice:
        """
        Complete travel advisory service for a location and date.
        
        Args:
            location: Location name (province or fuzzy match)
            date: Date for prediction (multiple formats supported)
            verbose: If True, log intermediate pipeline steps
        
        Returns:
            TravelAdvice with comprehensive travel recommendations
        
        Raises:
            ValueError: Invalid date format or unknown location
            RuntimeError: Weather service failure
        """
        
        try:
            if verbose:
                logger.info(f"[Pipeline] Starting with location='{location}', date='{date}'")
            
            # Normalize date
            normalized_date = normalize_date(date)
            if verbose:
                logger.info(f"[Pipeline] Date normalized: {date} → {normalized_date}")
            
            # Resolve location
            location_meta = resolve_location(location)
            if verbose:
                logger.info(f"[Pipeline] Location resolved: {location} → {location_meta}")
            
            # Predict weather
            if verbose:
                logger.info(f"[Pipeline] Fetching weather for {location_meta.province} on {normalized_date}")
            
            weather_data = predict_weather(
                date=normalized_date,
                location=location_meta.province
            )
            
            if verbose:
                logger.info(f"[Pipeline] Weather predicted")
            
            # Extract insights
            if verbose:
                logger.info("[Pipeline] Generating insights...")
            
            travel_insights = generate_insights(weather_data)
            
            if verbose:
                logger.info(f"[Pipeline] Comfort: {travel_insights.comfort_level}")
            
            # Generate advice
            if verbose:
                logger.info("[Pipeline] Generating travel advice...")
            
            travel_advice = generate_travel_advice(weather_data, travel_insights)
            
            if verbose:
                logger.info("[Pipeline] Travel advice generated successfully")
            
            return travel_advice
        
        except ValueError as e:
            logger.error(f"[Pipeline] Input validation error: {e}")
            raise
        except Exception as e:
            logger.error(f"[Pipeline] Unexpected error: {e}", exc_info=True)
            raise RuntimeError(f"Pipeline execution failed: {e}") from e


def get_travel_advice(
    location: str,
    date: str,
    verbose: bool = False
) -> TravelAdvice:
    """
    Main entry point for travel advice service.
    
    Args:
        location: Location name (province, city, or fuzzy match)
        date: Prediction date (YYYY-MM-DD, DD/MM/YYYY, "today", or "tomorrow")
        verbose: If True, log detailed pipeline execution
    
    Returns:
        TravelAdvice with comprehensive travel recommendations
    
    Raises:
        ValueError: Invalid date or unknown location
        RuntimeError: Weather service or prediction failure
    
    Examples:
        >>> advice = get_travel_advice("Gia Lai", "2026-01-15")
        >>> print(f"Comfort: {advice.comfort_level}")
    """
    
    return TravelPipeline.get_travel_advice(location, date, verbose=verbose)


if __name__ == "__main__":
    # Simple test
    try:
        advice = get_travel_advice("Gia Lai", "2026-01-15", verbose=True)
        print("\n" + "=" * 70)
        print("PIPELINE EXECUTION SUCCESSFUL")
        print("=" * 70)
        print(f"Summary: {advice.summary[:100]}...")
    except Exception as e:
        print(f"\nPIPELINE FAILED: {e}")
        import traceback
        traceback.print_exc()