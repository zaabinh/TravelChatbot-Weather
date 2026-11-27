#!/usr/bin/env python3
"""
Production Example: Travel Advisory Service
============================================

This demonstrates the complete pipeline in action with real output.

Usage:
    python examples/demo_pipeline.py
"""

import sys
import io
from pathlib import Path

# Fix Windows encoding
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

app_dir = Path(__file__).parent.parent / "app"
sys.path.insert(0, str(app_dir))

from services.travel_pipeline import get_travel_advice
from services.location_resolver import resolve_location
from json import dumps


def demo():
    """Run production demo"""
    
    print("=" * 80)
    print(" TRAVEL ADVISORY SERVICE - PRODUCTION DEMO")
    print("=" * 80)
    
    test_cases = [
        {
            "location": "Gia Lai",
            "date": "2026-01-15",
            "description": "Highland Region - Trekking Destination"
        },
        {
            "location": "Khanh Hoa", 
            "date": "2026-01-20",
            "description": "Coastal Region - Beach Holiday"
        },
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        location = test_case["location"]
        date = test_case["date"]
        description = test_case["description"]
        
        print(f"\n[DEMO {i}] {description}")
        print(f"Location: {location} | Date: {date}")
        print("-" * 80)
        
        try:
            advice = get_travel_advice(location, date)
            
            # Print structured output
            print("\n[TRAVEL ADVICE OUTPUT]")
            print(f"  Summary: {advice.summary}")
            print(f"\n  Comfort Level: {advice.comfort_level.upper()}")
            
            if advice.risks:
                print(f"\n  Identified Risks:")
                for risk in advice.risks:
                    print(f"    - {risk}")
            
            print(f"\n  Outfit Suggestion: {advice.outfit_suggestion}")
            
            if advice.recommended_activities:
                print(f"\n  Recommended Activities ({len(advice.recommended_activities)}):")
                for activity in advice.recommended_activities[:5]:
                    print(f"    + {activity}")
                if len(advice.recommended_activities) > 5:
                    print(f"    + ... and {len(advice.recommended_activities) - 5} more")
            
            if advice.avoid_activities:
                print(f"\n  Activities to Avoid ({len(advice.avoid_activities)}):")
                for activity in advice.avoid_activities[:3]:
                    print(f"    - {activity}")
                if len(advice.avoid_activities) > 3:
                    print(f"    - ... and {len(advice.avoid_activities) - 3} more")
            
            if advice.travel_tips:
                print(f"\n  Travel Tips:")
                for tip in advice.travel_tips:
                    print(f"    * {tip}")
            
            # JSON output
            print(f"\n[JSON OUTPUT]")
            json_str = dumps(advice.model_dump(), ensure_ascii=False, indent=2)
            print(json_str)
            
        except Exception as e:
            print(f"\n[ERROR] {e}")
            import traceback
            traceback.print_exc()
    
    print("\n" + "=" * 80)
    print(" END OF DEMO")
    print("=" * 80)


if __name__ == "__main__":
    demo()
