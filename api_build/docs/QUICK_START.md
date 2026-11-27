# Quick Reference: Travel Advisory Pipeline

## Installation & Setup

```bash
# No additional installation needed - uses existing services
# Ensure you're in the api_build directory
cd WeatherForecastingModule/api_build

# Run tests
python tests/test_simple.py

# Run demo
python examples/demo_pipeline.py
```

## Basic Usage

```python
from services.travel_pipeline import get_travel_advice

# Get advice for a location and date
advice = get_travel_advice("Gia Lai", "2026-01-15")

# Print results
print(advice.summary)
print(advice.comfort_level)
print(advice.recommended_activities)
print(advice.outfit_suggestion)
```

## Supported Date Formats

```python
# All of these work:
get_travel_advice("Gia Lai", "2026-01-15")      # ISO: YYYY-MM-DD
get_travel_advice("Gia Lai", "15/01/2026")      # European: DD/MM/YYYY
get_travel_advice("Gia Lai", "today")           # Relative
get_travel_advice("Gia Lai", "tomorrow")        # Relative
```

## Location Resolution

```python
# Exact match
get_travel_advice("Khanh Hoa", "2026-01-15")

# Fuzzy matching (60% similarity)
get_travel_advice("Ha Noi", "2026-01-15")       # → Hà Nội
get_travel_advice("ho chi minh", "2026-01-15")  # → TP. Hồ Chí Minh
get_travel_advice("khanh hoa", "2026-01-15")    # → Khánh Hòa
```

## Error Handling

```python
try:
    advice = get_travel_advice("InvalidPlace", "2025-01-01")
except ValueError as e:
    print(f"Input error: {e}")
    # Output: "Location 'InvalidPlace' not found in database. Similar: ..."
```

## TravelAdvice Fields

```python
advice.summary                 # str: Overall assessment
advice.comfort_level           # str: "rất dễ chịu", "dễ chịu", "trung bình", "khó chịu", "nguy hiểm"
advice.risks                   # List[str]: Identified weather risks
advice.notes                   # Optional[str]: Additional observations
advice.outfit_suggestion       # str: What to wear
advice.recommended_activities  # List[str]: Things to do
advice.avoid_activities        # List[str]: Things to avoid
advice.travel_tips            # List[str]: Practical advice
```

## Verbose Logging

```python
# Enable detailed pipeline logging
advice = get_travel_advice(
    location="Gia Lai",
    date="2026-01-15",
    verbose=True  # Logs each stage: date normalization, location resolution, etc.
)
```

## Available Provinces (63 Total)

**Coastal:** Hải Phòng, Quảng Ninh, Khánh Hòa, Đà Nẵng, Hạ Long, Cà Mau, Bà Rịa-Vũng Tàu, ...

**Highland:** Gia Lai, Lâm Đồng, Kon Tum, Đắk Lắk, Đắk Nông, ...

**Urban:** Hà Nội, TP. Hồ Chí Minh, Đà Nẵng, Hải Phòng, Cần Thơ, ...

For complete list: Check `data/geographical_information.csv`

## Architecture Overview

```
Input (location, date)
  ↓
[Normalize Date] → ISO format
  ↓
[Resolve Location] → Province metadata (terrain, area type)
  ↓
[Predict Weather] → WeatherData from ML models
  ↓
[Extract Insights] → Risk assessment & comfort level
  ↓
[Generate Advice] → Complete travel recommendation
  ↓
Output: TravelAdvice object
```

## Module Files

| Module | Purpose | Key Function |
|--------|---------|--------------|
| `travel_pipeline.py` | Orchestration | `get_travel_advice(location, date)` |
| `location_resolver.py` | Location metadata | `resolve_location(location_name)` |
| `date_normalizer.py` | Date parsing | `normalize_date(date_input)` |
| `date_predict_service.py` | Weather prediction | `predict(date, location)` |
| `insight_engine.py` | Risk assessment | `generate_insights(weather)` |
| `advice_generator.py` | Recommendations | `generate_travel_advice(...)` |

## Testing

```bash
# Run test suite
python tests/test_simple.py

# Expected: 5 PASSED, 0 FAILED

# Tests cover:
# - Highland scenarios (Gia Lai)
# - Coastal scenarios (Khánh Hòa)
# - Urban scenarios (TP. Hồ Chí Minh)
# - Invalid date handling
# - Unknown location handling
```

## Common Errors & Solutions

**Error:** `Location 'XXX' not found in database`
- **Solution:** Use exact Vietnamese spelling (with diacritics) or let fuzzy matching help
- **Example:** Use "Hà Nội" instead of "Ha Noi" (though fuzzy matching helps with the latter)

**Error:** `Invalid date format: 'XXX'. Supported formats: YYYY-MM-DD, DD/MM/YYYY, 'today', 'tomorrow'`
- **Solution:** Use one of the supported date formats

**Error:** `Cannot forecast for past dates`
- **Solution:** Use today or a future date within 30 days

## JSON Output Example

```json
{
  "summary": "Thời tiết ở mức trung bình, cần lưu ý khi lên kế hoạch.",
  "comfort_level": "trung bình",
  "risks": ["Gió khá mạnh", "Mưa nhẹ"],
  "notes": "Trời nắng, ánh nắng mạnh...",
  "outfit_suggestion": "Trang phục mỏng nhẹ, mũ rộng vành",
  "recommended_activities": [
    "Ngắm cảnh",
    "Chụp ảnh thiên nhiên",
    "Leo núi",
    "Trekking"
  ],
  "avoid_activities": [],
  "travel_tips": [
    "Nên mang theo áo khoác, ô gập",
    "Bổ sung nước thường xuyên"
  ]
}
```

## Performance Notes

- First run: ~2s (weather models load)
- Subsequent runs: ~1s (models cached)
- Location resolution: <10ms (singleton cached)
- Date normalization: <1ms

## Future Extensions

See `location_resolver.py` for design of:
- `resolve_location_by_latlon(lat, lon)` - Coordinate-based location resolution
- Haversine distance calculation
- MapBox/OpenStreetMap integration

## Support

For implementation details, see:
- `IMPLEMENTATION_SUMMARY.md` - Full architecture and design
- `DELIVERY_REPORT.txt` - Completion status and metrics
- Docstrings in each module file
- `examples/demo_pipeline.py` - Working examples
