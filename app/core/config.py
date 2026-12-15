import os
from pathlib import Path

DEFAULT_ALLOWED_ORIGINS = (
    "http://localhost:8000,http://127.0.0.1:8000,"
    "http://localhost:8080,http://127.0.0.1:8080"
)


def database_url():
    return os.environ["DATABASE_URL"]


def scan_hours():
    return float(os.getenv("SCAN_HOURS", "24"))


def screenshot_root():
    return Path(os.getenv("SCREENSHOT_ROOT", "/screenshots"))


def allowed_origins():
    raw = os.getenv("ALLOWED_ORIGINS", DEFAULT_ALLOWED_ORIGINS)
    return [origin.strip() for origin in raw.split(",") if origin.strip()]


def ai_provider():
    return os.getenv("AI_PROVIDER", "ollama")


def deepseek_model():
    return os.getenv("DEEPSEEK_MODEL", "deepseek-flash")


def deepseek_base_url():
    return os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")


def deepseek_api_key_or_none():
    return os.getenv("DEEPSEEK_API_KEY") or None


def deepseek_api_key():
    key = deepseek_api_key_or_none()
    if not key:
        raise RuntimeError("DEEPSEEK_API_KEY must be set when AI_PROVIDER=deepseek")
    return key


def ollama_model():
    return os.getenv("OLLAMA_MODEL", "qwen3-vl:8b")


def ollama_base_url():
    return os.getenv("OLLAMA_BASE_URL", "http://host.docker.internal:11434/v1")
