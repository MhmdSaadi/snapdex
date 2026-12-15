from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.ollama import OllamaProvider
from pydantic_ai.providers.openai import OpenAIProvider

from ..core import config
from ..repositories import ai_settings as ai_repo

_model = None
_model_key = None


def _snapshot() -> dict:
    row = ai_repo.get_ai_setting()
    if row is not None:
        provider = row.provider
        ollama_base_url = row.ollama_base_url
        ollama_model = row.ollama_model
        deepseek_base_url = row.deepseek_base_url
        deepseek_model = row.deepseek_model
        saved_key = row.deepseek_api_key
    else:
        provider = config.ai_provider()
        ollama_base_url = config.ollama_base_url()
        ollama_model = config.ollama_model()
        deepseek_base_url = config.deepseek_base_url()
        deepseek_model = config.deepseek_model()
        saved_key = None
    return {
        "provider": provider,
        "ollama_base_url": ollama_base_url,
        "ollama_model": ollama_model,
        "deepseek_base_url": deepseek_base_url,
        "deepseek_model": deepseek_model,
        "deepseek_api_key": saved_key or config.deepseek_api_key_or_none(),
    }


def _build_model(settings: dict):
    if settings["provider"] == "deepseek":
        api_key = settings["deepseek_api_key"]
        if not api_key:
            raise RuntimeError(
                "DeepSeek API key is not configured. Add it in Settings."
            )
        return OpenAIChatModel(
            settings["deepseek_model"],
            provider=OpenAIProvider(
                base_url=settings["deepseek_base_url"],
                api_key=api_key,
            ),
        )
    return OpenAIChatModel(
        settings["ollama_model"],
        provider=OllamaProvider(
            base_url=settings["ollama_base_url"],
        ),
    )


def get_model():
    global _model, _model_key
    settings = _snapshot()
    key = (
        settings["provider"],
        settings["ollama_base_url"],
        settings["ollama_model"],
        settings["deepseek_base_url"],
        settings["deepseek_model"],
        settings["deepseek_api_key"],
    )
    if _model is None or key != _model_key:
        _model = _build_model(settings)
        _model_key = key
    return _model


def invalidate_model() -> None:
    global _model, _model_key
    _model = None
    _model_key = None


class LazyAgent:
    def __init__(self, factory):
        self._factory = factory
        self._model = None
        self._agent = None

    def _get(self):
        current = get_model()
        if self._agent is None or self._model is not current:
            self._agent = self._factory(current)
            self._model = current
        return self._agent

    async def run(self, *args, **kwargs):
        return await self._get().run(*args, **kwargs)


def lazy_agent(factory) -> LazyAgent:
    return LazyAgent(factory)
