"""
Multi-Day Travel Planning Pipeline
==================================

Orchestrates multi-day trip processing:
1. Parse date range from user input
2. For each date: predict weather → generate insights → create advice
3. Aggregate results: risks, best/worst days, packing list
4. Generate trip-level summary

Author: Backend Engineering Team
Version: 1.0.0
"""

import logging
from datetime import datetime, timedelta
from typing import List, Optional, Tuple
from collections import defaultdict

from utils.date_normalizer import normalize_date
from utils.date_range_expander import get_date_range_from_input, parse_multiday_input
from services.location_resolver import resolve_location
from services.date_predict_service import predict as predict_weather
from services.insight_engine import generate_insights
from services.advice_generator import generate_travel_advice
from schemas.multiday import (
    MultiDayTripPlan,
    DailyPlan,
    RiskSummary,
    MultiDayPredictionResponse
)


logger = logging.getLogger(__name__)


class MultiDayTravelPipeline:
    """Orchestrates multi-day trip planning"""
    
    @staticmethod
    def process_trip(
        location: str,
        date_input: str,
        base_date: Optional[datetime] = None,
        verbose: bool = False
    ) -> MultiDayPredictionResponse:
        """
        Process a multi-day trip request.
        
        Args:
            location: Destination location (e.g., "Đà Nẵng", "Sa Pa")
            date_input: User date input (e.g., "3 ngày", "từ 10/6 đến 14/6")
            base_date: Reference date for relative calculations
            verbose: If True, log detailed processing steps
        
        Returns:
            MultiDayPredictionResponse with complete trip plan
        
        Raises:
            ValueError: Invalid location or date input
        """
        
        try:
            if verbose:
                logger.info(f"[MultiDay] Starting trip planning: location='{location}', date='{date_input}'")
            
            # Resolve location
            location_meta = resolve_location(location)
            if verbose:
                logger.info(f"[MultiDay] Location resolved: {location} → {location_meta.province}")
            
            # Parse date range
            if verbose:
                logger.info(f"[MultiDay] Parsing date range: '{date_input}'")
            
            date_list = get_date_range_from_input(
                date_input,
                base_date=base_date,
                max_days_ahead=30
            )
            
            if verbose:
                logger.info(f"[MultiDay] Date range expanded: {len(date_list)} days")
                for d in date_list:
                    logger.info(f"           - {d}")
            
            # Process each day
            daily_plans: List[DailyPlan] = []
            all_risks: dict = defaultdict(list)
            comfort_scores: List[int] = []
            
            for day_num, date_str in enumerate(date_list, 1):
                try:
                    if verbose:
                        logger.info(f"[MultiDay] Processing day {day_num}/{len(date_list)}: {date_str}")
                    
                    # Predict weather
                    weather_data = predict_weather(
                        date=date_str,
                        location=location_meta.province
                    )
                    
                    # Generate insights
                    insights = generate_insights(weather_data)
                    
                    # Generate advice
                    advice = generate_travel_advice(weather_data, insights)
                    
                    # Create daily plan
                    daily_plan = DailyPlan(
                        date=date_str,
                        day_number=day_num,
                        weather=weather_data,
                        insights=insights,
                        advice=advice,
                        status="success"
                    )
                    
                    daily_plans.append(daily_plan)
                    
                    # Collect data for aggregation
                    if hasattr(insights, 'comfort_level') and isinstance(insights.comfort_level, int):
                        comfort_scores.append(insights.comfort_level)
                    else:
                        comfort_scores.append(50)
                    
                    # Aggregate risks
                    if hasattr(insights, 'risks') and isinstance(insights.risks, list):
                        for risk in insights.risks:
                            if hasattr(risk, 'risk_type') and hasattr(risk, 'severity'):
                                risk_key = f"{risk.risk_type}_{risk.severity}"
                                all_risks[risk_key].append(date_str)
                    
                    if verbose:
                        logger.info(f"           Day {day_num} processed successfully")
                
                except Exception as e:
                    logger.warning(f"[MultiDay] Error processing day {day_num}: {e}")
                    daily_plans.append(DailyPlan(
                        date=date_str,
                        day_number=day_num,
                        status="error",
                        error=str(e)
                    ))
            
            # Generate aggregated insights
            if verbose:
                logger.info("[MultiDay] Generating aggregated trip insights...")
            
            trip_plan = MultiDayTravelPipeline._aggregate_trip_data(
                location_meta.province,
                date_list,
                daily_plans,
                all_risks,
                comfort_scores
            )
            
            if verbose:
                logger.info("[MultiDay] Trip planning completed successfully")
            
            return MultiDayPredictionResponse(
                status="success",
                plan=trip_plan,
                warnings=[]
            )
        
        except ValueError as e:
            logger.error(f"[MultiDay] Validation error: {e}")
            raise
        except Exception as e:
            logger.error(f"[MultiDay] Unexpected error: {e}", exc_info=True)
            raise RuntimeError(f"Multi-day planning failed: {e}") from e
    
    @staticmethod
    def _aggregate_trip_data(
        location: str,
        date_list: List[str],
        daily_plans: List[DailyPlan],
        all_risks: dict,
        comfort_scores: List[int]
    ) -> MultiDayTripPlan:
        """
        Aggregate daily data into trip-level summary.
        """
        
        # Calculate overall comfort
        valid_scores = [s for s in comfort_scores if isinstance(s, int)]
        avg_comfort = sum(valid_scores) / len(valid_scores) if valid_scores else 50
        if avg_comfort >= 80:
            overall_comfort = "rất dễ chịu"
        elif avg_comfort >= 60:
            overall_comfort = "dễ chịu"
        elif avg_comfort >= 40:
            overall_comfort = "trung bình"
        else:
            overall_comfort = "khó chịu"
        
        # Determine overall risk
        high_risk_days = sum(1 for plan in daily_plans if plan.insights and hasattr(plan.insights, 'risk_level') and plan.insights.risk_level == "high")
        if high_risk_days >= len(date_list) * 0.5:
            overall_risk = "high"
        elif high_risk_days > 0:
            overall_risk = "medium"
        else:
            overall_risk = "low"
        
        # Find best and worst days
        best_days = []
        worst_days = []
        for plan in daily_plans:
            if plan.insights and hasattr(plan.insights, 'comfort_level'):
                try:
                    comfort_val = int(plan.insights.comfort_level) if isinstance(plan.insights.comfort_level, str) else plan.insights.comfort_level
                    if comfort_val >= 70:
                        best_days.append(plan.date)
                    elif comfort_val < 40:
                        worst_days.append(plan.date)
                except (ValueError, TypeError):
                    pass
        
        # Aggregate risks
        risk_summaries = []
        for risk_key, dates in all_risks.items():
            if "_" in risk_key:
                risk_type, severity = risk_key.rsplit("_", 1)
                risk_summaries.append(RiskSummary(
                    risk_type=risk_type,
                    severity=severity,
                    days_affected=dates,
                    mitigation=_get_mitigation_strategies(risk_type)
                ))
        
        # Generate packing essentials
        packing_essentials = _generate_packing_list(daily_plans)
        
        # Generate trip summary
        trip_summary = _generate_trip_summary(
            location,
            len(date_list),
            overall_comfort,
            overall_risk,
            best_days,
            worst_days
        )
        
        return MultiDayTripPlan(
            trip_summary=trip_summary,
            destination=location,
            start_date=date_list[0],
            end_date=date_list[-1],
            total_days=len(date_list),
            overall_comfort=overall_comfort,
            overall_risk=overall_risk,
            daily_plan=daily_plans,
            overall_risks=risk_summaries,
            best_days=best_days,
            worst_days=worst_days,
            packing_essentials=packing_essentials,
            trip_tips=_generate_trip_tips(daily_plans)
        )


def _get_mitigation_strategies(risk_type: str) -> List[str]:
    """Get mitigation strategies for a risk type"""
    
    strategies = {
        "heat": [
            "Mang nước thủ công và đủ nước uống",
            "Mặc trang phục nhẹ, thoáng mát",
            "Tránh hoạt động ngoài trời vào giữa trưa",
            "Sử dụng kem chống nắng SPF 50+"
        ],
        "cold": [
            "Mang áo khoác ấm, lớp ngoài chống gió",
            "Mang khăn ấm, bao tay, mũ",
            "Uống nước ấm, tránh đồ lạnh",
            "Luyện tập nhẹ để giữ ấm"
        ],
        "rain": [
            "Mang áo mưa hoặc ô",
            "Mang túi chống nước cho đồ điện tử",
            "Mang giày đi bộ tốt với lực kéo tốt",
            "Tránh hoạt động ngoài trời"
        ],
        "wind": [
            "Mang áo khoác chống gió",
            "Cố định tất cả những thứ rời rạc",
            "Tránh hoạt động ở vị trí cao",
            "Mang kính bảo vệ mắt"
        ],
        "altitude": [
            "Đi lên từ từ để thích ứng",
            "Uống đủ nước",
            "Tránh hoạt động quá sức",
            "Có đủ ngủ"
        ],
        "terrain": [
            "Mang giày leo núi tốt",
            "Mang gậy trekking",
            "Đi trong nhóm hoặc với hướng dẫn địa phương",
            "Mang sơ cứu cơ bản"
        ]
    }
    
    return strategies.get(risk_type, ["Hãy chuẩn bị tốt và tuân thủ hướng dẫn địa phương"])


def _generate_packing_list(daily_plans: List[DailyPlan]) -> List[str]:
    """Generate comprehensive packing list for the trip"""
    
    packing_items = set()
    
    for plan in daily_plans:
        if not plan.advice:
            continue
        
        # Add items from advice
        if hasattr(plan.advice, 'outfit_suggestion'):
            packing_items.add(plan.advice.outfit_suggestion)
        
        if hasattr(plan.advice, 'travel_tips'):
            for tip in plan.advice.travel_tips:
                if any(item in tip.lower() for item in ["mang", "mặc", "giày", "áo", "mũ"]):
                    packing_items.add(tip)
    
    # Add essentials
    essentials = [
        "Chứng minh thư/Hộ chiếu",
        "Thẻ tín dụng/Tiền mặt",
        "Thuốc cá nhân",
        "Bộ sơ cứu cơ bản",
        "Tai nghe/Sạc điện thoại",
        "Bàn chải đánh răng/Kem đánh răng",
        "Xà phòng/Tắm"
    ]
    
    return list(packing_items)[:10] + essentials[:5]


def _generate_trip_tips(daily_plans: List[DailyPlan]) -> List[str]:
    """Generate trip-level tips"""
    
    tips = [
        "Hãy chuẩn bị sẵn các hoạt động trong nhà cho những ngày có thời tiết xấu",
        "Liên lạc với địa phương hoặc nhà hướng dẫn du lịch để cập nhật thời tiết",
        "Mang đủ nước uống và nước rửa tay sạch kẻm",
        "Giữ liên lạc với gia đình/bạn bè",
    ]
    
    # Add weather-specific tips
    has_rain = any(plan.weather and hasattr(plan.weather, 'condition') and plan.weather.condition == "rainy" 
                   for plan in daily_plans)
    has_heat = any(plan.weather and hasattr(plan.weather, 'temperature') and plan.weather.temperature > 30 
                   for plan in daily_plans)
    
    if has_rain:
        tips.append("Tránh lái xe vào những cơn mưa nặng, đặc biệt ở vùng núi")
    
    if has_heat:
        tips.append("Ngủ đủ và nghỉ ngơi vào buổi chiều khi quá nóng")
    
    return tips


def _generate_trip_summary(
    location: str,
    num_days: int,
    overall_comfort: str,
    overall_risk: str,
    best_days: List[str],
    worst_days: List[str]
) -> str:
    """Generate a natural language trip summary"""
    
    summary = f"Chuyến đi {num_days} ngày tới {location} được dự đoán có mức dễ chịu {overall_comfort} "
    
    if overall_risk == "low":
        summary += "và rủi ro thấp. "
    elif overall_risk == "medium":
        summary += "nhưng có rủi ro vừa phải. "
    else:
        summary += "với rủi ro cao. "
    
    if best_days:
        summary += f"Các ngày tốt nhất là {', '.join(best_days)}. "
    
    if worst_days:
        summary += f"Cần chuẩn bị cho những ngày khó chịu: {', '.join(worst_days)}."
    
    return summary


def get_multiday_plan(
    location: str,
    date_input: str,
    verbose: bool = False
) -> MultiDayPredictionResponse:
    """
    Main entry point for multi-day trip planning.
    
    Args:
        location: Destination location
        date_input: Date range (e.g., "3 ngày", "từ 10/6 đến 14/6")
        verbose: If True, log detailed processing
    
    Returns:
        MultiDayPredictionResponse with complete trip plan
    """
    
    return MultiDayTravelPipeline.process_trip(location, date_input, verbose=verbose)


if __name__ == "__main__":
    # Test
    try:
        response = get_multiday_plan("Đà Nẵng", "3 ngày", verbose=True)
        print("\n" + "=" * 70)
        print("MULTI-DAY TRIP PLANNING SUCCESSFUL")
        print("=" * 70)
        print(f"Trip: {response.plan.total_days} days to {response.plan.destination}")
        print(f"Overall Comfort: {response.plan.overall_comfort}")
        print(f"Overall Risk: {response.plan.overall_risk}")
        print(f"Best Days: {response.plan.best_days}")
        print(f"Worst Days: {response.plan.worst_days}")
    except Exception as e:
        print(f"\nTRIP PLANNING FAILED: {e}")
        import traceback
        traceback.print_exc()
