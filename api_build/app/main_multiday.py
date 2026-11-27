"""
Multi-Day Trip Planning API Endpoint
====================================

FastAPI endpoint for handling multi-day trip planning requests.
Extends main.py with /trip/multiday route.

Integration:
- POST /trip/multiday
- Request: { location, date_input }
- Response: MultiDayPredictionResponse with complete trip plan

Author: Backend Engineering Team
Version: 1.0.0
"""

import logging
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from services.multiday_pipeline import get_multiday_plan
from schemas.multiday import MultiDayPredictionResponse


logger = logging.getLogger(__name__)
router = APIRouter(prefix="/trip", tags=["multiday"])


class MultiDayTripRequest(BaseModel):
    """Request model for multi-day trip planning"""
    
    location: str = Field(..., description="Destination location (e.g., 'Đà Nẵng', 'Sa Pa')")
    date_input: str = Field(..., description="Date range (e.g., '3 ngày', 'từ 10/6 đến 14/6')")
    verbose: bool = Field(False, description="Enable detailed logging")


@router.post("/multiday", response_model=MultiDayPredictionResponse)
async def plan_multiday_trip(request: MultiDayTripRequest) -> MultiDayPredictionResponse:
    """
    Plan a multi-day trip with weather predictions and advice.
    
    **Input patterns:**
    - Duration-based: "3 ngày", "3 days", "hai tuần"
    - Date range: "từ 10/6 đến 14/6", "10/6-14/6"
    - Relative: "tuần sau", "next month"
    
    **Returns:**
    - Daily breakdown with weather and advice per day
    - Aggregated risks across the trip
    - Best and worst days identification
    - Comprehensive packing list
    - Trip-level recommendations
    
    **Example:**
    ```json
    {
        "location": "Đà Nẵng",
        "date_input": "3 ngày từ hôm nay"
    }
    ```
    """
    
    try:
        logger.info(f"[API] Multi-day trip request: location='{request.location}', date='{request.date_input}'")
        
        # Validate input
        if not request.location or not request.location.strip():
            raise HTTPException(status_code=400, detail="Location is required")
        
        if not request.date_input or not request.date_input.strip():
            raise HTTPException(status_code=400, detail="Date input is required")
        
        # Process trip
        response = get_multiday_plan(
            location=request.location.strip(),
            date_input=request.date_input.strip(),
            verbose=request.verbose
        )
        
        logger.info(f"[API] Multi-day trip planned successfully: {request.location} ({response.plan.total_days} days)")
        
        return response
    
    except ValueError as e:
        logger.error(f"[API] Validation error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    
    except Exception as e:
        logger.error(f"[API] Error planning multi-day trip: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Trip planning failed: {str(e)}")


@router.get("/multiday/help")
async def multiday_help():
    """Get help and examples for multi-day trip planning"""
    
    return {
        "description": "Multi-day trip planning endpoint",
        "url": "/trip/multiday",
        "method": "POST",
        "request": {
            "location": "string (required) - destination (e.g., 'Đà Nẵng', 'Sa Pa')",
            "date_input": "string (required) - date range (e.g., '3 ngày', 'từ 10/6 đến 14/6')",
            "verbose": "boolean (optional) - enable detailed logging"
        },
        "examples": [
            {
                "description": "3-day trip to Da Nang",
                "request": {
                    "location": "Đà Nẵng",
                    "date_input": "3 ngày từ hôm nay"
                }
            },
            {
                "description": "Date range trip to Sa Pa",
                "request": {
                    "location": "Sa Pa",
                    "date_input": "từ 10/6 đến 14/6"
                }
            },
            {
                "description": "Week-long trip",
                "request": {
                    "location": "Huế",
                    "date_input": "một tuần"
                }
            }
        ],
        "response": {
            "status": "success|partial|error",
            "plan": {
                "trip_summary": "string",
                "destination": "string",
                "start_date": "YYYY-MM-DD",
                "end_date": "YYYY-MM-DD",
                "total_days": "number",
                "overall_comfort": "string",
                "overall_risk": "low|medium|high",
                "daily_plan": [
                    {
                        "date": "YYYY-MM-DD",
                        "day_number": "number",
                        "weather": "WeatherData object",
                        "insights": "TravelInsights object",
                        "advice": "TravelAdvice object",
                        "status": "success|error"
                    }
                ],
                "overall_risks": [
                    {
                        "risk_type": "string",
                        "severity": "low|medium|high",
                        "days_affected": ["YYYY-MM-DD"],
                        "mitigation": ["string"]
                    }
                ],
                "best_days": ["YYYY-MM-DD"],
                "worst_days": ["YYYY-MM-DD"],
                "packing_essentials": ["string"],
                "trip_tips": ["string"]
            },
            "warnings": ["string"]
        }
    }


if __name__ == "__main__":
    # Test endpoint
    import asyncio
    
    async def test():
        request = MultiDayTripRequest(
            location="Đà Nẵng",
            date_input="3 ngày",
            verbose=True
        )
        try:
            response = await plan_multiday_trip(request)
            print("\n✅ Multi-day endpoint test passed")
            print(f"   Trip: {response.plan.total_days} days to {response.plan.destination}")
        except HTTPException as e:
            print(f"\n❌ Endpoint test failed: {e.detail}")
    
    asyncio.run(test())
