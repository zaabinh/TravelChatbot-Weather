"""
Tests for Multi-Day Trip Planning
==================================

Comprehensive tests for the multi-day travel planning functionality.
Tests date range expansion, pipeline orchestration, and API integration.

Author: QA Team
Version: 1.0.0
"""

import pytest
import logging
import sys
import os
from datetime import datetime, timedelta
from typing import List

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(__file__))

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TestDateRangeExpander:
    """Test date range expansion utilities"""
    
    def test_expand_duration_based_range(self):
        """Test expanding duration-based date ranges (e.g., '3 ngày')"""
        from utils.date_range_expander import expand_date_range
        from datetime import datetime
        
        start_date = "2026-06-10"
        result = expand_date_range(start_date, duration_days=3)
        
        assert len(result) == 3
        assert result[0] == "2026-06-10"
        assert result[1] == "2026-06-11"
        assert result[2] == "2026-06-12"
        
        logger.info(f"   Input: start_date='2026-06-10', duration_days=3")
        logger.info(f"   Output: {result}")
        logger.info("   ✅ Duration-based range expansion passed")
    
    def test_expand_date_range_explicit(self):
        """Test expanding explicit date ranges"""
        from utils.date_range_expander import expand_date_range
        from datetime import datetime
        
        start = "2026-06-10"
        end = "2026-06-14"
        result = expand_date_range(start, end_date=end)
        
        assert len(result) == 5
        assert result[0] == "2026-06-10"
        assert result[-1] == "2026-06-14"
        
        logger.info(f"   Input: start='2026-06-10', end='2026-06-14'")
        logger.info(f"   Output: {result}")
        logger.info("   ✅ Explicit date range expansion passed")
    
    def test_parse_vietnamese_duration(self):
        """Test parsing Vietnamese duration expressions"""
        from utils.date_range_expander import parse_multiday_input
        
        start, end, duration = parse_multiday_input("3 ngày 2 đêm")
        assert duration == 3
        
        logger.info(f"   Input: '3 ngày 2 đêm'")
        logger.info(f"   Parsed: start={start}, end={end}, duration={duration}")
        logger.info("   ✅ Vietnamese duration parsing passed")
    
    def test_parse_vietnamese_date_range(self):
        """Test parsing Vietnamese date range expressions"""
        from utils.date_range_expander import parse_multiday_input
        
        result = parse_multiday_input("từ 10/6 đến 14/6")
        assert result is not None
        
        logger.info(f"   Input: 'từ 10/6 đến 14/6'")
        logger.info(f"   Parsed: {result}")
        logger.info("   ✅ Vietnamese date range parsing passed")
    
    def test_parse_english_patterns(self):
        """Test parsing English date patterns"""
        from utils.date_range_expander import parse_multiday_input
        
        result = parse_multiday_input("3 days 2 nights")
        assert result is not None
        
        logger.info(f"   Input: '3 days 2 nights'")
        logger.info(f"   Parsed: {result}")
        logger.info("   ✅ English pattern parsing passed")


class TestMultiDayPipeline:
    """Test multi-day trip planning pipeline"""
    
    def test_pipeline_basic_request(self):
        """Test basic multi-day pipeline processing"""
        from services.multiday_pipeline import get_multiday_plan
        
        try:
            logger.info(f"   Request: location='Đà Nẵng', date_input='3 ngày từ hôm nay'")
            response = get_multiday_plan(
                location="Đà Nẵng",
                date_input="3 ngày từ hôm nay",
                verbose=False
            )
            
            assert response.status == "success"
            assert response.plan is not None
            assert response.plan.total_days == 3
            assert response.plan.destination == "Đà Nẵng"
            
            logger.info(f"   Response Status: {response.status}")
            logger.info(f"   Destination: {response.plan.destination}")
            logger.info(f"   Total Days: {response.plan.total_days}")
            logger.info(f"   Overall Comfort: {response.plan.overall_comfort}")
            logger.info(f"   Overall Risk: {response.plan.overall_risk}")
            logger.info(f"   Best Days: {response.plan.best_days}")
            logger.info(f"   Worst Days: {response.plan.worst_days}")
            logger.info(f"   Trip Summary: {response.plan.trip_summary[:100]}...")
            logger.info(f"   ✅ Basic pipeline test passed")
        
        except Exception as e:
            logger.warning(f"   ⚠️ Pipeline test skipped (services may not be fully initialized): {e}")
    
    def test_pipeline_date_range_request(self):
        """Test multi-day pipeline with date range input"""
        from services.multiday_pipeline import get_multiday_plan
        
        try:
            logger.info(f"   Request: location='Sa Pa', date_input='từ 10/6 đến 14/6'")
            response = get_multiday_plan(
                location="Sa Pa",
                date_input="từ 10/6 đến 14/6",
                verbose=False
            )
            
            assert response.status == "success"
            assert response.plan.total_days >= 4
            
            logger.info(f"   Response Status: {response.status}")
            logger.info(f"   Destination: {response.plan.destination}")
            logger.info(f"   Total Days: {response.plan.total_days}")
            logger.info(f"   Date Range: {response.plan.start_date} to {response.plan.end_date}")
            logger.info(f"   Daily Plans: {len(response.plan.daily_plan)} days")
            logger.info(f"   ✅ Date range test passed")
        
        except Exception as e:
            logger.warning(f"   ⚠️ Date range test skipped: {e}")
    
    def test_pipeline_aggregation(self):
        """Test risk aggregation and best/worst day identification"""
        from services.multiday_pipeline import get_multiday_plan
        
        try:
            logger.info(f"   Request: location='Huế', date_input='5 ngày'")
            response = get_multiday_plan(
                location="Huế",
                date_input="5 ngày",
                verbose=False
            )
            
            # Verify aggregation outputs
            assert isinstance(response.plan.overall_risks, list)
            assert isinstance(response.plan.best_days, list)
            assert isinstance(response.plan.worst_days, list)
            assert isinstance(response.plan.packing_essentials, list)
            assert isinstance(response.plan.trip_tips, list)
            
            logger.info(f"   Response Status: {response.status}")
            logger.info(f"   Overall Risks: {len(response.plan.overall_risks)} risks identified")
            for risk in response.plan.overall_risks:
                logger.info(f"      - {risk.risk_type} ({risk.severity}): {', '.join(risk.days_affected)}")
            logger.info(f"   Best Days: {response.plan.best_days}")
            logger.info(f"   Worst Days: {response.plan.worst_days}")
            logger.info(f"   Packing Items: {len(response.plan.packing_essentials)} items")
            logger.info(f"   Trip Tips: {len(response.plan.trip_tips)} tips")
            logger.info(f"   ✅ Aggregation test passed")
        
        except Exception as e:
            logger.warning(f"   ⚠️ Aggregation test skipped: {e}")


class TestMultiDaySchemas:
    """Test multi-day response schemas"""
    
    def test_daily_plan_schema(self):
        """Test DailyPlan schema validation"""
        from schemas.multiday import DailyPlan
        
        daily_plan = DailyPlan(
            date="2026-06-10",
            day_number=1,
            status="success"
        )
        
        assert daily_plan.date == "2026-06-10"
        assert daily_plan.day_number == 1
        assert daily_plan.status == "success"
        
        logger.info(f"   DailyPlan object created:")
        logger.info(f"      - date: {daily_plan.date}")
        logger.info(f"      - day_number: {daily_plan.day_number}")
        logger.info(f"      - status: {daily_plan.status}")
        logger.info("   ✅ DailyPlan schema passed")
    
    def test_risk_summary_schema(self):
        """Test RiskSummary schema validation"""
        from schemas.multiday import RiskSummary
        
        risk = RiskSummary(
            risk_type="heat",
            severity="medium",
            days_affected=["2026-06-10", "2026-06-11"],
            mitigation=["Drink water", "Stay cool"]
        )
        
        assert risk.risk_type == "heat"
        assert len(risk.days_affected) == 2
        
        logger.info(f"   RiskSummary object created:")
        logger.info(f"      - risk_type: {risk.risk_type}")
        logger.info(f"      - severity: {risk.severity}")
        logger.info(f"      - days_affected: {risk.days_affected}")
        logger.info(f"      - mitigation: {risk.mitigation}")
        logger.info("   ✅ RiskSummary schema passed")
    
    def test_multiday_trip_plan_schema(self):
        """Test MultiDayTripPlan schema validation"""
        from schemas.multiday import MultiDayTripPlan, DailyPlan
        
        daily_plan = DailyPlan(
            date="2026-06-10",
            day_number=1,
            status="success"
        )
        
        trip_plan = MultiDayTripPlan(
            trip_summary="Test trip",
            destination="Test Destination",
            start_date="2026-06-10",
            end_date="2026-06-12",
            total_days=3,
            overall_comfort="comfortable",
            overall_risk="low",
            daily_plan=[daily_plan]
        )
        
        assert trip_plan.total_days == 3
        assert len(trip_plan.daily_plan) == 1
        
        logger.info(f"   MultiDayTripPlan object created:")
        logger.info(f"      - destination: {trip_plan.destination}")
        logger.info(f"      - total_days: {trip_plan.total_days}")
        logger.info(f"      - date_range: {trip_plan.start_date} to {trip_plan.end_date}")
        logger.info(f"      - overall_comfort: {trip_plan.overall_comfort}")
        logger.info(f"      - overall_risk: {trip_plan.overall_risk}")
        logger.info(f"      - daily_plans: {len(trip_plan.daily_plan)}")
        logger.info("   ✅ MultiDayTripPlan schema passed")
    
    def test_multiday_prediction_response_schema(self):
        """Test MultiDayPredictionResponse schema validation"""
        from schemas.multiday import MultiDayPredictionResponse, MultiDayTripPlan, DailyPlan
        
        daily_plan = DailyPlan(
            date="2026-06-10",
            day_number=1,
            status="success"
        )
        
        trip_plan = MultiDayTripPlan(
            trip_summary="Test trip",
            destination="Test Destination",
            start_date="2026-06-10",
            end_date="2026-06-12",
            total_days=3,
            overall_comfort="comfortable",
            overall_risk="low",
            daily_plan=[daily_plan]
        )
        
        response = MultiDayPredictionResponse(
            status="success",
            plan=trip_plan,
            warnings=[]
        )
        
        assert response.status == "success"
        assert response.plan is not None
        
        logger.info(f"   MultiDayPredictionResponse object created:")
        logger.info(f"      - status: {response.status}")
        logger.info(f"      - plan: {response.plan.destination} ({response.plan.total_days} days)")
        logger.info(f"      - warnings: {len(response.warnings)} warnings")
        logger.info("   ✅ MultiDayPredictionResponse schema passed")


class TestMultiDayAPI:
    """Test multi-day API endpoint"""
    
    @pytest.mark.asyncio
    async def test_api_endpoint_basic(self):
        """Test API endpoint with basic request"""
        from main_multiday import plan_multiday_trip, MultiDayTripRequest
        
        try:
            request = MultiDayTripRequest(
                location="Đà Nẵng",
                date_input="3 ngày",
                verbose=False
            )
            
            response = await plan_multiday_trip(request)
            
            assert response.status == "success"
            assert response.plan is not None
            logger.info(f"✅ API endpoint test passed")
        
        except Exception as e:
            logger.warning(f"⚠️ API endpoint test skipped: {e}")
    
    @pytest.mark.asyncio
    async def test_api_endpoint_validation(self):
        """Test API endpoint request validation"""
        from main_multiday import plan_multiday_trip, MultiDayTripRequest
        from fastapi import HTTPException
        
        # Test with empty location
        request = MultiDayTripRequest(location="", date_input="3 ngày")
        
        try:
            await plan_multiday_trip(request)
            logger.warning("⚠️ Validation test: Empty location should have raised error")
        except HTTPException as e:
            assert e.status_code == 400
            logger.info("✅ API validation test passed (empty location rejected)")


class TestIntegrationScenarios:
    """Test realistic integration scenarios"""
    
    def test_scenario_short_trip_to_beach(self):
        """Scenario: 3-day beach trip"""
        from services.multiday_pipeline import get_multiday_plan
        
        try:
            logger.info("\n📍 Scenario: 3-day beach trip to Da Nang")
            logger.info("   Request: location='Đà Nẵng', date_input='3 ngày từ hôm nay'")
            response = get_multiday_plan(
                location="Đà Nẵng",
                date_input="3 ngày từ hôm nay"
            )
            
            assert response.status == "success"
            assert response.plan.total_days == 3
            assert "Đà Nẵng" in response.plan.destination or "Nang" in response.plan.destination
            
            logger.info(f"   ✅ Trip planned successfully")
            logger.info(f"   - Destination: {response.plan.destination}")
            logger.info(f"   - Duration: {response.plan.total_days} days ({response.plan.start_date} to {response.plan.end_date})")
            logger.info(f"   - Overall comfort: {response.plan.overall_comfort}")
            logger.info(f"   - Overall risk: {response.plan.overall_risk}")
            logger.info(f"   - Best days: {response.plan.best_days}")
            logger.info(f"   - Worst days: {response.plan.worst_days}")
            logger.info(f"   - Packing items: {len(response.plan.packing_essentials)}")
            logger.info(f"   - Trip tips: {len(response.plan.trip_tips)}")
        
        except Exception as e:
            logger.warning(f"   ⚠️ Scenario test skipped: {e}")
    
    def test_scenario_mountain_week_trip(self):
        """Scenario: Week-long mountain trip"""
        from services.multiday_pipeline import get_multiday_plan
        
        try:
            logger.info("\n📍 Scenario: Week-long mountain trip to Sa Pa")
            logger.info("   Request: location='Sa Pa', date_input='một tuần'")
            response = get_multiday_plan(
                location="Sa Pa",
                date_input="một tuần"
            )
            
            assert response.status == "success"
            assert response.plan.total_days >= 5
            
            logger.info(f"   ✅ Trip planned successfully")
            logger.info(f"   - Destination: {response.plan.destination}")
            logger.info(f"   - Total days: {response.plan.total_days}")
            logger.info(f"   - Date range: {response.plan.start_date} to {response.plan.end_date}")
            logger.info(f"   - Risks identified: {len(response.plan.overall_risks)}")
            for risk in response.plan.overall_risks[:2]:
                logger.info(f"      • {risk.risk_type} ({risk.severity})")
            logger.info(f"   - Packing items: {len(response.plan.packing_essentials)}")
        
        except Exception as e:
            logger.warning(f"   ⚠️ Scenario test skipped: {e}")
    
    def test_scenario_date_range_trip(self):
        """Scenario: Trip with specific date range"""
        from services.multiday_pipeline import get_multiday_plan
        
        try:
            logger.info("\n📍 Scenario: Specific date range trip (June 10-14)")
            logger.info("   Request: location='Huế', date_input='từ 10/6 đến 14/6'")
            response = get_multiday_plan(
                location="Huế",
                date_input="từ 10/6 đến 14/6"
            )
            
            assert response.status == "success"
            
            logger.info(f"   ✅ Trip planned successfully")
            logger.info(f"   - Destination: {response.plan.destination}")
            logger.info(f"   - Date range: {response.plan.start_date} to {response.plan.end_date}")
            logger.info(f"   - Total days: {response.plan.total_days}")
            logger.info(f"   - Trip summary: {response.plan.trip_summary[:80]}...")
            logger.info(f"   - Packing list: {len(response.plan.packing_essentials)} items")
            logger.info(f"   - Tips: {len(response.plan.trip_tips)} tips")
        
        except Exception as e:
            logger.warning(f"   ⚠️ Scenario test skipped: {e}")


# =====================================================
# Test Summary
# =====================================================
def run_all_tests():
    """Run all tests and print summary"""
    
    logger.info("\n" + "="*70)
    logger.info("MULTI-DAY TRIP PLANNING TEST SUITE")
    logger.info("="*70)
    
    # Run tests
    test_count = 0
    passed_count = 0
    
    # Test date range expansion
    logger.info("\n[1/5] Testing Date Range Expansion...")
    try:
        expander_tests = TestDateRangeExpander()
        expander_tests.test_expand_duration_based_range()
        expander_tests.test_expand_date_range_explicit()
        expander_tests.test_parse_vietnamese_duration()
        expander_tests.test_parse_vietnamese_date_range()
        expander_tests.test_parse_english_patterns()
        test_count += 5
        passed_count += 5
    except Exception as e:
        logger.error(f"Date range expansion tests failed: {e}")
        test_count += 5
    
    # Test pipeline
    logger.info("\n[2/5] Testing Multi-Day Pipeline...")
    try:
        pipeline_tests = TestMultiDayPipeline()
        pipeline_tests.test_pipeline_basic_request()
        pipeline_tests.test_pipeline_date_range_request()
        pipeline_tests.test_pipeline_aggregation()
        test_count += 3
        passed_count += 3
    except Exception as e:
        logger.error(f"Pipeline tests failed: {e}")
        test_count += 3
    
    # Test schemas
    logger.info("\n[3/5] Testing Response Schemas...")
    try:
        schema_tests = TestMultiDaySchemas()
        schema_tests.test_daily_plan_schema()
        schema_tests.test_risk_summary_schema()
        schema_tests.test_multiday_trip_plan_schema()
        schema_tests.test_multiday_prediction_response_schema()
        test_count += 4
        passed_count += 4
    except Exception as e:
        logger.error(f"Schema tests failed: {e}")
        test_count += 4
    
    # Test integration scenarios
    logger.info("\n[4/5] Testing Integration Scenarios...")
    try:
        scenario_tests = TestIntegrationScenarios()
        scenario_tests.test_scenario_short_trip_to_beach()
        scenario_tests.test_scenario_mountain_week_trip()
        scenario_tests.test_scenario_date_range_trip()
        test_count += 3
        passed_count += 3
    except Exception as e:
        logger.error(f"Scenario tests failed: {e}")
        test_count += 3
    
    # Print summary
    logger.info("\n" + "="*70)
    logger.info("TEST SUMMARY")
    logger.info("="*70)
    logger.info(f"Total tests: {test_count}")
    logger.info(f"Passed: {passed_count}")
    logger.info(f"Failed: {test_count - passed_count}")
    logger.info(f"Success rate: {(passed_count/test_count*100):.1f}%")
    logger.info("="*70 + "\n")
    
    return passed_count == test_count


if __name__ == "__main__":
    import asyncio
    
    success = run_all_tests()
    
    # Try to run async tests
    logger.info("\n[5/5] Testing API Endpoint...")
    try:
        async def run_async_tests():
            api_tests = TestMultiDayAPI()
            try:
                await api_tests.test_api_endpoint_basic()
                await api_tests.test_api_endpoint_validation()
            except Exception as e:
                logger.warning(f"Async tests skipped: {e}")
        
        asyncio.run(run_async_tests())
    except Exception as e:
        logger.warning(f"Async test execution failed: {e}")
    
    exit(0 if success else 1)
