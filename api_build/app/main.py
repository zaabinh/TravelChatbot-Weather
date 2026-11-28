"""FastAPI app. Run from repo root: uvicorn api_build.app.main:app"""
import asyncio
import json
import logging
import threading
import time
from collections import defaultdict, deque
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse

from .config import Settings
from .schemas.api import AdvisoryResponse, ForecastRequest, ForecastResponse
from .services.advisory import make_advisory
from .services.forecast_service import ApiError, ForecastService

log = logging.getLogger("api")


def _err(status: int, code: str, message: str) -> JSONResponse:
    return JSONResponse({"error": {"code": code, "message": message}}, status_code=status)


def _ms(a: float, b: float) -> float:
    return round((b - a) * 1000, 1)


def create_app(settings: Settings | None = None, service: ForecastService | None = None, http_client=None) -> FastAPI:
    s = settings or Settings.from_env()
    svc = service or ForecastService(s)
    hits: dict[str, deque] = defaultdict(deque)
    lock = threading.Lock()

    @asynccontextmanager
    async def lifespan(app):
        if service is None:
            # load in the background so the port opens at once (slow imports on a 0.1-CPU host); /ready reports progress
            threading.Thread(target=svc.load, name="model-loader", daemon=True).start()
        yield

    app = FastAPI(title="Vietnam Weather Forecast API", version="1.0.0", lifespan=lifespan)
    app.state.svc = svc
    app.add_middleware(CORSMiddleware, allow_origins=list(s.allowed_origins), allow_methods=["GET", "POST"],
                       allow_headers=["*"])

    @app.middleware("http")
    async def guard(request: Request, call_next):
        t0 = time.perf_counter()
        if request.url.path.startswith("/api/") and request.method != "OPTIONS":
            # Use the LAST X-Forwarded-For hop: it is appended by the platform proxy (Render), whereas earlier hops
            # are client-supplied and spoofable. No header -> socket peer. shortcut: per-process window; use edge limits for multi-worker.
            ip = (request.headers.get("x-forwarded-for", "").split(",")[-1].strip()
                  or (request.client.host if request.client else "?"))
            now = time.monotonic()
            with lock:
                q = hits[ip]
                while q and now - q[0] > 60:
                    q.popleft()
                limited = len(q) >= s.rate_limit_per_min
                if not limited:
                    q.append(now)
                if len(hits) > 10000:  # bound memory
                    for k in [k for k, v in hits.items() if not v or now - v[-1] > 60]:
                        del hits[k]
            if limited:
                return _err(429, "rate_limited", "Too many requests, slow down.")
        response = await call_next(request)
        log.info(json.dumps({"method": request.method, "path": request.url.path, "status": response.status_code,
                             "ms": _ms(t0, time.perf_counter())}))
        return response

    @app.exception_handler(ApiError)
    async def _api_error(_, e: ApiError):
        return _err(e.status, e.code, e.message)

    @app.exception_handler(RequestValidationError)
    async def _validation(_, e: RequestValidationError):
        errs = e.errors()
        fields = {str(x["loc"][-1]) for x in errs if x.get("loc")}
        code = "invalid_date" if "issue_date" in fields else "unsupported_horizon" if "days" in fields else "validation_error"
        msg = "; ".join(f"{'.'.join(map(str, x['loc'][1:]))}: {x['msg']}" for x in errs)
        return _err(422, code, msg)

    @app.exception_handler(Exception)
    async def _unhandled(_, e: Exception):
        log.exception("unhandled error")
        return _err(500, "internal_error", "Internal server error.")

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.get("/ready")
    def ready():
        if svc.ready_error:
            return JSONResponse({"status": "not_ready", "detail": svc.ready_error}, status_code=503)
        return {"status": "ready", "model_version": svc.model_version}

    async def bounded(fn, *args):
        """Run blocking work in the threadpool with an overall deadline (the worker thread itself can't be killed)."""
        try:
            return await asyncio.wait_for(run_in_threadpool(fn, *args), s.request_timeout_s)
        except asyncio.TimeoutError:
            raise ApiError(504, "timeout", "Request timed out.")

    @app.get("/api/v1/locations")
    async def locations():
        return {"locations": [x.model_dump() for x in await bounded(svc.list_locations)]}

    @app.get("/api/v1/model")
    async def model():
        return await bounded(svc.model_info)

    @app.post("/api/v1/forecast", response_model=ForecastResponse)
    async def forecast(req: ForecastRequest):
        return await bounded(svc.forecast, req)

    def _advisory(req: ForecastRequest):
        t0 = time.perf_counter()
        fc = svc.forecast(req)
        t1 = time.perf_counter()
        adv = make_advisory(fc, s, http_client)
        t2 = time.perf_counter()
        return {"forecast": fc, "advisory": adv,
                "timing_ms": {"forecast": _ms(t0, t1), "advisory": _ms(t1, t2), "total": _ms(t0, t2)}}

    @app.post("/api/v1/advisory", response_model=AdvisoryResponse)
    async def advisory(req: ForecastRequest):
        return await bounded(_advisory, req)

    return app


app = create_app()
