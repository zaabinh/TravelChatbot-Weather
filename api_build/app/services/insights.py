"""Deterministic insight engine (rule thresholds; wind is daily max 10 m wind in km/h)."""
from ..schemas.api import Insight, Risk

# (min_km_h, severity, label) highest first; ~39 km/h = Beaufort 6 strong breeze, ~50 = Beaufort 7 near gale
WIND = [(62, 5, "Gale-force winds"), (50, 4, "Very strong winds"), (39, 3, "Strong winds"), (29, 2, "Fresh breeze")]
RAIN = [(50, 5, "Extremely heavy rain"), (30, 4, "Heavy rain"), (15, 3, "Moderate to heavy rain"), (5, 2, "Moderate rain"), (0.5, 1, "Light rain")]
PENALTY = {1: 5, 2: 12, 3: 25, 4: 40, 5: 55}


def _first(table, value):
    return next(((s, l) for t, s, l in table if value >= t), None)


def build_insight(p: dict, terrain: str = "lowland", area: str = "rural") -> Insight:
    risks: list[Risk] = []
    positives: list[str] = []

    def add(sev, label):
        risks.append(Risk(severity=sev, label=label))

    tmax, tmin, hum, rain, wind, cloud = (p[k] for k in ("temp_max", "temp_min", "humidity", "rain_sum", "wind_speed", "cloud_cover"))
    if tmax >= 38: add(5, "Dangerous heat")
    elif tmax >= 35: add(4, "Extreme heat")
    elif tmax >= 32: add(2, "Hot afternoon")
    if tmin <= 10: add(4, "Very cold")
    elif tmin <= 15: add(3 if terrain == "highland" else 2, "Cold mornings and nights")
    if hum >= 85 and tmax >= 30: add(2, "Hot and muggy")
    elif hum <= 30: add(1, "Very dry air")
    if (r := _first(RAIN, rain)): add(*r)
    if (w := _first(WIND, wind)): add(*w)
    if cloud >= 90 and rain < 0.5: add(1, "Overcast skies")
    if terrain == "highland" and rain >= 15: add(3, "Landslide and slippery road risk")
    if terrain == "coastal" and (wind >= 39 or rain >= 50): add(4, "Rough seas, unsafe for water activities")
    if area == "urban" and rain >= 40: add(3, "Urban flooding risk")

    if rain < 0.5: positives.append("Dry day")
    if 22 <= p["temp"] <= 29 and 40 <= hum <= 75: positives.append("Comfortable temperature")
    if wind < 20: positives.append("Light winds")
    if 25 <= cloud <= 75 and rain < 0.5: positives.append("Partly cloudy, gentler sun")

    score = max(0, 100 - sum(PENALTY[r.severity] for r in risks))
    worst = max((r.severity for r in risks), default=0)
    level = ("very_pleasant" if score >= 85 else "pleasant" if score >= 70 else "moderate" if score >= 50
             else "unpleasant" if score >= 30 else "hazardous")
    if worst >= 5: level = "hazardous"
    return Insight(comfort_level=level, travel_score=score, outdoor_friendly=score >= 70 and worst <= 2,
                   positives=positives, risks=sorted(risks, key=lambda r: -r.severity))
