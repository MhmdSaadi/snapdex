from ..agents import model as agent_model
from ..core import config
from ..repositories import ai_settings as ai_repo
from ..schemas.ai_settings import AISettingsIn, AISettingsOut


def _effective_saved() -> dict:
    row = ai_repo.get_ai_setting()
    if row is not None:
        return {
            "provider": row.provider,
            "ollama_base_url": row.ollama_base_url,
            "ollama_model": row.ollama_model,
            "deepseek_base_url": row.deepseek_base_url,
            "deepseek_model": row.deepseek_model,
            "saved_deepseek_api_key": row.deepseek_api_key,
        }
    return {
        "provider": config.ai_provider(),
        "ollama_base_url": config.ollama_base_url(),
        "ollama_model": config.ollama_model(),
        "deepseek_base_url": config.deepseek_base_url(),
        "deepseek_model": config.deepseek_model(),
        "saved_deepseek_api_key": None,
    }


def _effective_api_key(saved_key: str | None) -> str | None:
    return saved_key or config.deepseek_api_key_or_none()


def _public(settings: dict) -> AISettingsOut:
    return AISettingsOut(
        provider=settings["provider"],
        ollamaBaseUrl=settings["ollama_base_url"],
        ollamaModel=settings["ollama_model"],
        deepseekBaseUrl=settings["deepseek_base_url"],
        deepseekModel=settings["deepseek_model"],
        hasDeepseekApiKey=bool(_effective_api_key(settings["saved_deepseek_api_key"])),
    )


def _validate_url(value: str, label: str) -> str:
    url = value.strip()
    if not (url.startswith("http://") or url.startswith("https://")):
        raise ValueError(f"{label} must start with http:// or https://")
    if any(char.isspace() for char in url):
        raise ValueError(f"{label} must be a valid URL")
    return url


def get_public_ai_settings() -> AISettingsOut:
    return _public(_effective_saved())


def save_ai_settings(payload: AISettingsIn) -> AISettingsOut:
    current = _effective_saved()
    ollama_base_url = _validate_url(payload.ollamaBaseUrl, "Ollama base URL")
    ollama_model = payload.ollamaModel.strip()
    deepseek_base_url = _validate_url(payload.deepseekBaseUrl, "DeepSeek base URL")
    deepseek_model = payload.deepseekModel.strip()
    if not ollama_model:
        raise ValueError("Ollama model cannot be empty")
    if not deepseek_model:
        raise ValueError("DeepSeek model cannot be empty")

    saved_key = current["saved_deepseek_api_key"]
    if payload.clearDeepseekApiKey:
        saved_key = None
    elif payload.deepseekApiKey and payload.deepseekApiKey.strip():
        saved_key = payload.deepseekApiKey.strip()

    effective_key = _effective_api_key(saved_key)
    if payload.provider == "deepseek" and not effective_key:
        raise ValueError("A DeepSeek API key is required when using DeepSeek")

    row = ai_repo.save_ai_setting(
        payload.provider,
        ollama_base_url,
        ollama_model,
        deepseek_base_url,
        deepseek_model,
        saved_key,
    )
    agent_model.invalidate_model()
    return _public(
        {
            "provider": row.provider,
            "ollama_base_url": row.ollama_base_url,
            "ollama_model": row.ollama_model,
            "deepseek_base_url": row.deepseek_base_url,
            "deepseek_model": row.deepseek_model,
            "saved_deepseek_api_key": row.deepseek_api_key,
        }
    )
