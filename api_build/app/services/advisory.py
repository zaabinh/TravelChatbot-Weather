"""Travel advisory: rule-based baseline + optional LLM (OpenAI-compatible chat completions via httpx)."""
import json
import logging

import httpx
from pydantic import ValidationError

from ..config import Settings
from ..schemas.api import Advisory, ForecastResponse

log = logging.getLogger("advisory")

ACTIVITIES = {
    "coastal": ["Beach walk", "Seafood dining", "Sunset photography", "Boat trip"],
    "highland": ["Scenic viewpoints", "Light trekking", "Coffee and tea farms", "Camping"],
    "lowland": ["City walking tour", "Local markets", "Countryside visit", "Cafes and street food"],
}
INDOOR = ["Museums and exhibitions", "Cafes and local cuisine", "Shopping malls"]
WATER = {"Beach walk", "Boat trip", "Sunset photography"}
HIKE = {"Light trekking", "Camping", "Scenic viewpoints"}


def rule_based(fc: ForecastResponse, reason: str | None = None) -> Advisory:
    days = fc.days
    score = sum(d.insight.travel_score for d in days) / len(days)
    worst = max((r.severity for d in days for r in d.insight.risks), default=0)
    suit = "good" if score >= 70 and worst <= 2 else "fair" if score >= 45 and worst <= 3 else "poor"
    risks = list(dict.fromkeys(r.label for d in days for r in d.insight.risks))
    p = [d.predicted for d in days]
    tmax, tmin = max(x.temp_max for x in p), min(x.temp_min for x in p)
    rain, wind = max(x.rain_sum for x in p), max(x.wind_speed for x in p)
    terrain = fc.location.terrain
    pool = ACTIVITIES.get(terrain, ACTIVITIES["lowland"])
    avoid = []
    if rain >= 15:
        avoid += [a for a in pool if a in WATER | HIKE]
    if wind >= 39 and terrain == "coastal":
        avoid += [a for a in pool if a in WATER]
    if tmax >= 35:
        avoid.append("Strenuous outdoor activity at midday")
    if suit == "poor":
        avoid.append("Long outdoor excursions")
    avoid = list(dict.fromkeys(avoid))
    rec = [a for a in pool if a not in avoid] if suit != "poor" else []
    if suit != "good":
        rec += INDOOR
    outfit = ["Light, breathable clothing"] if tmax >= 30 else ["Comfortable everyday clothing"]
    if tmin <= 18:
        outfit.append("Warm layer for mornings and evenings")
    if rain >= 0.5:
        outfit.append("Rain jacket or umbrella")
    if tmax >= 32:
        outfit.append("Hat and sunscreen")
    tips = []
    if rain >= 5:
        tips.append("Check the forecast again before heading out; plan indoor backups.")
    if tmax >= 32:
        tips.append("Drink plenty of water and avoid the midday sun.")
    if wind >= 39:
        tips.append("Secure loose items and avoid exposed areas.")
    tips.append("Forecasts further from the issue date are less certain.")
    word = {"good": "favourable", "fair": "mixed", "poor": "unfavourable"}[suit]
    summary = (f"Conditions in {fc.location.name} look {word} for the next {len(days)} day(s): "
               f"highs up to {tmax:.0f} C, lows down to {tmin:.0f} C, up to {rain:.0f} mm of rain.")
    return Advisory(source="rule_based", llm_model=None, fallback_reason=reason, suitability=suit,
                    summary=summary, risks=risks, recommended_activities=rec, avoid_activities=avoid,
                    outfit=outfit, tips=tips)


SYSTEM = ("You are a travel weather advisor. You receive model forecasts and deterministic insights as JSON. "
          "Use ONLY that data; never invent or alter weather values, dates or places. Reply with a single JSON "
          'object, no markdown, with keys: "suitability" ("good"|"fair"|"poor"), "summary" (string), '
          '"risks" (list of strings), "recommended_activities", "avoid_activities", "outfit", "tips" '
          "(lists of strings). Write in English.")


def _payload(fc: ForecastResponse) -> str:
    return json.dumps({
        "location": fc.location.name, "terrain": fc.location.terrain, "units": fc.units,
        "days": [{"date": d.date, "horizon": d.horizon, "predicted": d.predicted.model_dump(),
                  "insight": d.insight.model_dump()} for d in fc.days]}, ensure_ascii=False)


def llm_advisory(fc: ForecastResponse, s: Settings, client: httpx.Client | None = None) -> Advisory:
    """Raises on any failure; caller falls back."""
    body = {"model": s.llm_model, "temperature": 0.3, "response_format": {"type": "json_object"},
            "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": _payload(fc)}]}
    url = s.llm_base_url.rstrip("/") + "/chat/completions"
    headers = {"Authorization": f"Bearer {s.llm_api_key}"}
    own = client is None
    client = client or httpx.Client(timeout=s.llm_timeout_s)
    try:
        r = client.post(url, json=body, headers=headers, timeout=s.llm_timeout_s)
        r.raise_for_status()
        data = json.loads(r.json()["choices"][0]["message"]["content"])
        data.pop("source", None), data.pop("llm_model", None), data.pop("fallback_reason", None)
        return Advisory(**data, source="llm", llm_model=s.llm_model, fallback_reason=None)
    finally:
        if own:
            client.close()


def make_advisory(fc: ForecastResponse, s: Settings, client: httpx.Client | None = None) -> Advisory:
    if not s.llm_api_key:
        return rule_based(fc, "llm_not_configured")
    try:
        return llm_advisory(fc, s, client)
    except httpx.TimeoutException:
        reason = "llm_timeout"
    except httpx.HTTPStatusError as e:
        reason = f"llm_http_{e.response.status_code}"
    except httpx.HTTPError:
        reason = "llm_unreachable"
    except (json.JSONDecodeError, ValidationError, KeyError, IndexError, TypeError, ValueError, AttributeError):
        reason = "llm_invalid_response"
    log.warning("llm advisory failed: %s", reason)
    return rule_based(fc, reason)
