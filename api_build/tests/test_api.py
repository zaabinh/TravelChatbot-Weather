import json

import httpx
import pytest
from fastapi.testclient import TestClient

from api_build.app.config import Settings
from api_build.app.main import create_app
from api_build.app.schemas.api import Advisory, ForecastRequest, ForecastResponse
from api_build.app.services.advisory import make_advisory, rule_based
from api_build.app.services.forecast_service import ApiError, ForecastService
from api_build.app.services.insights import build_insight
from api_build.app.services.locations import LocationResolver

PRED = dict(temp=27.0, temp_min=24.0, temp_max=31.0, humidity=70.0, rain_sum=2.0, wind_speed=15.0, cloud_cover=50.0)


class FakeService(ForecastService):
    def __init__(self, s):
        super().__init__(s)
        self.ready_error = None
        self.resolver = LocationResolver(["Hà Nội", "Đà Nẵng"])

    model_version = "test-v1"

    def list_locations(self):
        return []

    def forecast(self, req: ForecastRequest):
        if self.resolver.resolve(req.location) is None:
            raise ApiError(404, "unknown_location", "Unknown location")
        days = [{"date": f"2026-01-0{h + 1}", "horizon": h, "predicted": PRED, "observed": None,
                 "insight": build_insight(PRED).model_dump()} for h in range(1, req.days + 1)]
        return ForecastResponse.model_validate({
            "location": {"name": "Hà Nội", "lat": 21.0, "lon": 105.8, "terrain": "lowland", "climate_zone": "x"},
            "mode": req.mode, "issue_date": "2026-01-01", "history_source": "packaged-dataset",
            "model_version": "test-v1", "units": {"temp": "°C"}, "days": days,
            "timing_ms": {"history": 1.0, "inference": 1.0, "total": 2.0}})


def make(llm_key="", rate=1000, client=None):
    s = Settings(llm_api_key=llm_key, rate_limit_per_min=rate)
    return TestClient(create_app(s, FakeService(s), client)), s


BODY = {"location": "Ha Noi", "mode": "live", "days": 2}


def test_health():
    c, _ = make()
    assert c.get("/health").json() == {"status": "ok"}


def test_ready_ok_and_not_ready_when_model_dir_missing():
    c, _ = make()
    assert c.get("/ready").json() == {"status": "ready", "model_version": "test-v1"}
    with TestClient(create_app(Settings(model_dir="does/not/exist"))) as c2:  # real service, lifespan loads
        r = c2.get("/ready")
        assert r.status_code == 503 and r.json()["status"] == "not_ready"
        assert c2.post("/api/v1/forecast", json=BODY).json()["error"]["code"] == "model_not_ready"


@pytest.mark.parametrize("body,code", [
    ({**BODY, "days": 0}, "unsupported_horizon"),
    ({**BODY, "days": 8}, "unsupported_horizon"),
    ({**BODY, "issue_date": "2026-13-45"}, "invalid_date"),
    ({**BODY, "mode": "bogus"}, "validation_error"),
    ({"days": 3}, "validation_error"),
])
def test_validation_errors(body, code):
    c, _ = make()
    r = c.post("/api/v1/forecast", json=body)
    assert r.status_code == 422 and r.json()["error"]["code"] == code


def test_unknown_location_404():
    c, _ = make()
    r = c.post("/api/v1/forecast", json={**BODY, "location": "Atlantis"})
    assert r.status_code == 404 and r.json()["error"]["code"] == "unknown_location"


def test_forecast_ok_and_default_days():
    c, _ = make()
    r = c.post("/api/v1/forecast", json={"location": "da nang"})
    assert r.status_code == 200 and len(r.json()["days"]) == 3


def test_rate_limit_429():
    c, _ = make(rate=2)
    codes = [c.post("/api/v1/forecast", json=BODY).status_code for _ in range(3)]
    assert codes == [200, 200, 429]
    assert c.post("/api/v1/forecast", json=BODY).json()["error"]["code"] == "rate_limited"
    assert c.get("/health").status_code == 200  # probes are not limited


def _llm_client(handler):
    return httpx.Client(transport=httpx.MockTransport(handler))


GOOD = {"suitability": "good", "summary": "Nice.", "risks": [], "recommended_activities": ["a"],
        "avoid_activities": [], "outfit": ["b"], "tips": ["c"]}


def test_advisory_llm_success():
    def h(req):
        assert json.loads(req.content)["response_format"] == {"type": "json_object"}
        return httpx.Response(200, json={"choices": [{"message": {"content": json.dumps(GOOD)}}]})
    c, s = make("k", client=_llm_client(h))
    j = c.post("/api/v1/advisory", json=BODY).json()
    assert j["advisory"]["source"] == "llm" and j["advisory"]["fallback_reason"] is None
    Advisory.model_validate(j["advisory"])


@pytest.mark.parametrize("handler,reason", [
    (lambda r: (_ for _ in ()).throw(httpx.ConnectTimeout("t")), "llm_timeout"),
    (lambda r: httpx.Response(429, json={}), "llm_http_429"),
    (lambda r: httpx.Response(200, json={"choices": [{"message": {"content": "not json"}}]}), "llm_invalid_response"),
    (lambda r: httpx.Response(200, json={"choices": [{"message": {"content": json.dumps({**GOOD, "suitability": "great"})}}]}),
     "llm_invalid_response"),
])
def test_llm_failure_falls_back(handler, reason):
    c, _ = make("k", client=_llm_client(handler))
    r = c.post("/api/v1/advisory", json=BODY)
    assert r.status_code == 200
    a = Advisory.model_validate(r.json()["advisory"])
    assert a.source == "rule_based" and a.fallback_reason == reason and a.llm_model is None
    assert len(r.json()["forecast"]["days"]) == 2


def test_no_key_uses_rule_based():
    c, _ = make("")
    assert c.post("/api/v1/advisory", json=BODY).json()["advisory"]["fallback_reason"] == "llm_not_configured"


def test_insight_thresholds_and_rule_advisory_poor():
    bad = {**PRED, "rain_sum": 55.0, "wind_speed": 65.0}
    i = build_insight(bad, "coastal")
    assert i.comfort_level == "hazardous" and not i.outdoor_friendly and i.risks[0].severity == 5
    assert build_insight(PRED).outdoor_friendly
    fc = FakeService(Settings()).forecast(ForecastRequest(location="ha noi", days=1))
    fc.days[0].insight = i
    assert rule_based(fc).suitability == "poor"


def test_location_resolver_diacritics():
    r = LocationResolver(["Hà Nội", "TP. Hồ Chí Minh", "Đà Nẵng"])
    assert r.resolve("ha noi") == "Hà Nội" and r.resolve("DA NANG") == "Đà Nẵng"
    assert r.resolve("tp ho chi minh") == "TP. Hồ Chí Minh" and r.resolve("nowhere") is None
