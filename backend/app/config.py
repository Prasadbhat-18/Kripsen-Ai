import os
from dataclasses import dataclass
from functools import lru_cache

from dotenv import load_dotenv


load_dotenv()


def _as_bool(value: str | None, default: bool) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    app_name: str = os.getenv("APP_NAME", "SecureAI Data Intelligence Hub API")
    api_prefix: str = os.getenv("API_PREFIX", "")
    max_content_length: int = int(os.getenv("MAX_CONTENT_LENGTH", "20000"))
    allowed_origins_raw: str = os.getenv(
        "ALLOWED_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000"
    )
    enable_rate_limit: bool = _as_bool(os.getenv("ENABLE_RATE_LIMIT"), True)
    rate_limit_default: str = os.getenv("RATE_LIMIT_DEFAULT", "20/minute")

    @property
    def allowed_origins(self) -> list[str]:
        return [origin.strip() for origin in self.allowed_origins_raw.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
