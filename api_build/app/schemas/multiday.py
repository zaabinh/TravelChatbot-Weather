"""
Multi-Day Trip Response Schema
=============================

Defines response structure for multi-day trip planning:
- Per-day weather & advice
- Overall trip summary
- Risk aggregation
- Best days analysis

Author: Backend Engineering Team
Version: 1.0.0
"""

from pydantic import BaseModel, Field
from typing import List, Optional
from schemas.weather import WeatherData
from schemas.insights import TravelInsights
from schemas.response import TravelAdvice


class DailyPlan(BaseModel):
    """Single day in a multi-day trip"""
    
    date: str = Field(..., description="Date in YYYY-MM-DD format")
    day_number: int = Field(..., description="Day 1, 2, 3, etc.")
    weather: Optional[WeatherData] = Field(None, description="Weather prediction for the day")
    insights: Optional[TravelInsights] = Field(None, description="Travel insights")
    advice: Optional[TravelAdvice] = Field(None, description="Travel advice")
    status: str = Field("success", description="Status: success, unavailable, error")
    error: Optional[str] = Field(None, description="Error message if status is error")


class RiskSummary(BaseModel):
    """Aggregated risk information"""
    
    risk_type: str = Field(..., description="Type of risk: heat, cold, rain, wind, altitude, terrain")
    severity: str = Field(..., description="Severity: low, medium, high")
    days_affected: List[str] = Field(..., description="List of dates when this risk occurs")
    mitigation: List[str] = Field(default_factory=list, description="Mitigation strategies")


class MultiDayTripPlan(BaseModel):
    """Complete multi-day trip plan"""
    
    trip_summary: str = Field(..., description="Overall summary of the trip")
    destination: str = Field(..., description="Destination location")
    start_date: str = Field(..., description="Trip start date (YYYY-MM-DD)")
    end_date: str = Field(..., description="Trip end date (YYYY-MM-DD)")
    total_days: int = Field(..., description="Total number of days")
    overall_comfort: str = Field(..., description="Overall comfort level: rất dễ chịu, dễ chịu, trung bình, khó chịu, nguy hiểm")
    overall_risk: str = Field(..., description="Overall risk: low, medium, high")
    
    daily_plan: List[DailyPlan] = Field(..., description="Detailed plan for each day")
    
    overall_risks: List[RiskSummary] = Field(default_factory=list, description="Aggregated risks across all days")
    best_days: List[str] = Field(default_factory=list, description="Days with best weather/conditions")
    worst_days: List[str] = Field(default_factory=list, description="Days with worst weather/conditions")
    
    packing_essentials: List[str] = Field(default_factory=list, description="Packing list for the entire trip")
    trip_tips: List[str] = Field(default_factory=list, description="General tips for the entire trip")
    emergency_contacts: Optional[dict] = Field(None, description="Emergency contact info by region if needed")


class MultiDayPredictionResponse(BaseModel):
    """API response for multi-day predictions"""
    
    status: str = Field(..., description="Response status: success, partial, error")
    plan: MultiDayTripPlan = Field(..., description="The trip plan")
    warnings: List[str] = Field(default_factory=list, description="Any warnings or notes")
