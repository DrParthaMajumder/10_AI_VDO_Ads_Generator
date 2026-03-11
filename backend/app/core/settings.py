import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv

from app.exceptions import ConfigurationError


_ENV_LOADED = False


# For development: load .env to get all the API keys, URLs, and secrets automatically.
def _load_env_once() -> None:
    """Load backend/.env exactly once.

    Uses an absolute path so it works regardless of current working directory.
    """

    global _ENV_LOADED
    if _ENV_LOADED:
        return

    app_env = (os.getenv("APP_ENV") or os.getenv("ENV") or "development").strip().lower()
    force = (os.getenv("LOAD_DOTENV") or "").strip().lower() in {"1", "true", "yes", "y", "on"}
    if app_env == "production" and not force:
        _ENV_LOADED = True
        return

    backend_dir = Path(__file__).resolve().parents[2]
    env_path = backend_dir / ".env"
    if env_path.exists():
        load_dotenv(dotenv_path=env_path, override=False)
    _ENV_LOADED = True


def _require(name: str) -> str:
    value = (os.getenv(name) or "").strip()
    if not value:
        raise ConfigurationError(
            f"Missing required env var: {name}",
            details={"env_var": name},
        )
    return value


def _optional(name: str) -> Optional[str]:
    value = (os.getenv(name) or "").strip()
    return value or None


def _get_bool(name: str, default: bool = False) -> bool:
    raw = (os.getenv(name) or "").strip().lower()
    if not raw:
        return default
    return raw in {"1", "true", "yes", "y", "on"}


@dataclass(frozen=True)
class Settings:
    supabase_url: str
    supabase_anon_key: Optional[str]
    supabase_service_role_key: Optional[str]

    heygen_api_key: Optional[str]
    openrouter_api_key: Optional[str]

    imagekit_public_key: Optional[str]
    imagekit_private_key: Optional[str]
    imagekit_url_endpoint: Optional[str]

    inngest_dev: bool
    inngest_signing_key: Optional[str]


def _build_settings() -> Settings:
    _load_env_once()

    inngest_dev = _get_bool("INNGEST_DEV", default=False)
    signing_key = (os.getenv("INNGEST_SIGNING_KEY") or "").strip() or None

    return Settings(
        supabase_url=_require("SUPABASE_URL"),
        supabase_anon_key=_optional("SUPABASE_ANON_KEY"),
        supabase_service_role_key=_optional("SUPABASE_SERVICE_ROLE_KEY"),
        heygen_api_key=_optional("HEYGEN_API_KEY"),
        openrouter_api_key=_optional("OPENROUTER_API_KEY"),
        imagekit_public_key=_optional("IMAGEKIT_PUBLIC_KEY"),
        imagekit_private_key=_optional("IMAGEKIT_PRIVATE_KEY"),
        imagekit_url_endpoint=_optional("IMAGEKIT_URL_ENDPOINT"),
        inngest_dev=inngest_dev,
        inngest_signing_key=signing_key,
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return _build_settings()
