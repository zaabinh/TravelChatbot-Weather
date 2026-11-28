"""Env-driven settings. Read at app creation, no side effects on import."""
import os
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Settings:
    model_dir: str = "models/v1"
    allowed_origins: tuple = ("http://localhost:3000",)
    llm_api_key: str = ""
    llm_base_url: str = "https://generativelanguage.googleapis.com/v1beta/openai/"
    llm_model: str = "gemini-flash-lite-latest"
    llm_timeout_s: float = 15.0
    rate_limit_per_min: int = 30
    history_ttl_s: int = 3600
    history_timeout_s: float = 8.0
    max_concurrent_inference: int = 2
    busy_wait_s: float = 10.0  # queue short bursts; a 7-day forecast takes ~2 s at 0.1 CPU
    request_timeout_s: float = 30.0
    evaluation_report_url: str = ""

    @classmethod
    def from_env(cls) -> "Settings":
        e = os.environ.get
        origins = tuple(o.strip() for o in e("ALLOWED_ORIGINS", "http://localhost:3000").split(",") if o.strip())
        return cls(
            model_dir=e("MODEL_DIR", cls.model_dir),
            allowed_origins=origins,
            llm_api_key=e("LLM_API_KEY", ""),
            llm_base_url=e("LLM_BASE_URL", cls.llm_base_url),
            llm_model=e("LLM_MODEL", cls.llm_model),
            llm_timeout_s=float(e("LLM_TIMEOUT_S", cls.llm_timeout_s)),
            rate_limit_per_min=int(e("RATE_LIMIT_PER_MIN", cls.rate_limit_per_min)),
            history_ttl_s=int(e("HISTORY_TTL_S", cls.history_ttl_s)),
            history_timeout_s=float(e("HISTORY_TIMEOUT_S", cls.history_timeout_s)),
            max_concurrent_inference=int(e("MAX_CONCURRENT_INFERENCE", cls.max_concurrent_inference)),
            request_timeout_s=float(e("REQUEST_TIMEOUT_S", cls.request_timeout_s)),
            evaluation_report_url=e("EVALUATION_REPORT_URL", ""),
        )
