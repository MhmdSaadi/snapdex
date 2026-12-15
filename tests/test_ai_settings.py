import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.agents import model as agent_model
from app.core import config
from app.models import AiSetting
from app.repositories import ai_settings as ai_repo
from app.routes import ai_settings as ai_route
from app.schemas.ai_settings import AISettingsIn, AISettingsOut
from app.services import ai_settings


def setting_row(**overrides):
    values = {
        "id": 1,
        "provider": "ollama",
        "ollama_base_url": "http://host.docker.internal:11434/v1",
        "ollama_model": "qwen3-vl:8b",
        "deepseek_base_url": "https://api.deepseek.com",
        "deepseek_model": "deepseek-flash",
        "deepseek_api_key": None,
    }
    values.update(overrides)
    return AiSetting(**values)


def payload(**overrides):
    values = {
        "provider": "ollama",
        "ollamaBaseUrl": "http://localhost:11434/v1",
        "ollamaModel": "qwen3-vl:8b",
        "deepseekBaseUrl": "https://api.deepseek.com",
        "deepseekModel": "deepseek-flash",
    }
    values.update(overrides)
    return AISettingsIn(**values)


def test_public_settings_fall_back_to_env_defaults(monkeypatch):
    monkeypatch.setattr(ai_repo, "get_ai_setting", lambda: None)
    monkeypatch.setattr(config, "ai_provider", lambda: "ollama")
    monkeypatch.setattr(config, "ollama_base_url", lambda: "http://env-ollama/v1")
    monkeypatch.setattr(config, "ollama_model", lambda: "env-model")
    monkeypatch.setattr(config, "deepseek_base_url", lambda: "https://env-deepseek")
    monkeypatch.setattr(config, "deepseek_model", lambda: "env-deepseek-model")
    monkeypatch.setattr(config, "deepseek_api_key_or_none", lambda: None)

    result = ai_settings.get_public_ai_settings()

    assert result == AISettingsOut(
        provider="ollama",
        ollamaBaseUrl="http://env-ollama/v1",
        ollamaModel="env-model",
        deepseekBaseUrl="https://env-deepseek",
        deepseekModel="env-deepseek-model",
        hasDeepseekApiKey=False,
    )


def test_public_settings_report_env_api_key_without_leaking_it(monkeypatch):
    monkeypatch.setattr(ai_repo, "get_ai_setting", lambda: None)
    monkeypatch.setattr(config, "ai_provider", lambda: "deepseek")
    monkeypatch.setattr(config, "ollama_base_url", lambda: "http://ollama/v1")
    monkeypatch.setattr(config, "ollama_model", lambda: "ollama-model")
    monkeypatch.setattr(config, "deepseek_base_url", lambda: "https://deepseek")
    monkeypatch.setattr(config, "deepseek_model", lambda: "deepseek-model")
    monkeypatch.setattr(config, "deepseek_api_key_or_none", lambda: "secret-env-key")

    result = ai_settings.get_public_ai_settings()

    assert result.hasDeepseekApiKey is True
    assert "secret-env-key" not in result.model_dump_json()


def test_save_keeps_existing_key_when_field_is_empty(monkeypatch):
    existing = setting_row(deepseek_api_key="saved-key")
    monkeypatch.setattr(ai_repo, "get_ai_setting", lambda: existing)
    saved = {}

    def fake_save(*args):
        saved["args"] = args
        return setting_row(
            provider="deepseek",
            ollama_base_url=args[1],
            ollama_model=args[2],
            deepseek_base_url=args[3],
            deepseek_model=args[4],
            deepseek_api_key=args[5],
        )

    monkeypatch.setattr(ai_repo, "save_ai_setting", fake_save)
    invalidated = []
    monkeypatch.setattr(
        agent_model, "invalidate_model", lambda: invalidated.append(True)
    )

    result = ai_settings.save_ai_settings(
        payload(provider="deepseek", deepseekApiKey="")
    )

    assert saved["args"][5] == "saved-key"
    assert result.hasDeepseekApiKey is True
    assert "saved-key" not in result.model_dump_json()
    assert invalidated == [True]


def test_save_updates_or_clears_key(monkeypatch):
    existing = setting_row(deepseek_api_key="saved-key")
    monkeypatch.setattr(ai_repo, "get_ai_setting", lambda: existing)
    monkeypatch.setattr(config, "deepseek_api_key_or_none", lambda: None)
    captured = []

    def fake_save(*args):
        captured.append(args)
        return setting_row(deepseek_api_key=args[5])

    monkeypatch.setattr(ai_repo, "save_ai_setting", fake_save)
    monkeypatch.setattr(agent_model, "invalidate_model", lambda: None)

    updated = ai_settings.save_ai_settings(payload(deepseekApiKey="new-key"))
    assert captured[-1][5] == "new-key"
    assert updated.hasDeepseekApiKey is True

    cleared = ai_settings.save_ai_settings(payload(clearDeepseekApiKey=True))
    assert captured[-1][5] is None
    assert cleared.hasDeepseekApiKey is False


def test_deepseek_requires_api_key(monkeypatch):
    monkeypatch.setattr(ai_repo, "get_ai_setting", lambda: None)
    monkeypatch.setattr(config, "deepseek_api_key_or_none", lambda: None)
    saved = []
    monkeypatch.setattr(ai_repo, "save_ai_setting", lambda *args: saved.append(args))

    with pytest.raises(ValueError, match="API key"):
        ai_settings.save_ai_settings(payload(provider="deepseek"))

    assert saved == []


def test_invalid_url_rejected(monkeypatch):
    monkeypatch.setattr(ai_repo, "get_ai_setting", lambda: None)
    with pytest.raises(ValueError, match="Ollama base URL"):
        ai_settings.save_ai_settings(payload(ollamaBaseUrl="ftp://bad"))


def test_ai_settings_routes(monkeypatch):
    app = FastAPI()
    app.include_router(ai_route.router)
    client = TestClient(app)
    out = AISettingsOut(
        provider="ollama",
        ollamaBaseUrl="http://localhost:11434/v1",
        ollamaModel="qwen3-vl:8b",
        deepseekBaseUrl="https://api.deepseek.com",
        deepseekModel="deepseek-flash",
        hasDeepseekApiKey=False,
    )
    monkeypatch.setattr(ai_settings, "get_public_ai_settings", lambda: out)
    monkeypatch.setattr(ai_settings, "save_ai_settings", lambda data: out)

    response = client.get("/api/settings/ai")
    assert response.status_code == 200
    assert response.json()["provider"] == "ollama"

    response = client.put(
        "/api/settings/ai",
        json={
            "provider": "ollama",
            "ollamaBaseUrl": "http://localhost:11434/v1",
            "ollamaModel": "qwen3-vl:8b",
            "deepseekBaseUrl": "https://api.deepseek.com",
            "deepseekModel": "deepseek-flash",
        },
    )
    assert response.status_code == 200
    assert response.json()["hasDeepseekApiKey"] is False
    assert "deepseekApiKey" not in response.json()

    bad = client.put(
        "/api/settings/ai",
        json={
            "provider": "bad",
            "ollamaBaseUrl": "http://localhost:11434/v1",
            "ollamaModel": "qwen3-vl:8b",
            "deepseekBaseUrl": "https://api.deepseek.com",
            "deepseekModel": "deepseek-flash",
        },
    )
    assert bad.status_code == 422

    def fail_save(data):
        raise ValueError("A DeepSeek API key is required when using DeepSeek")

    monkeypatch.setattr(ai_settings, "save_ai_settings", fail_save)
    response = client.put(
        "/api/settings/ai",
        json={
            "provider": "deepseek",
            "ollamaBaseUrl": "http://localhost:11434/v1",
            "ollamaModel": "qwen3-vl:8b",
            "deepseekBaseUrl": "https://api.deepseek.com",
            "deepseekModel": "deepseek-flash",
        },
    )
    assert response.status_code == 400


@pytest.fixture(autouse=True)
def reset_agent_model():
    agent_model.invalidate_model()
    yield
    agent_model.invalidate_model()


def test_get_model_uses_saved_ollama_settings(monkeypatch):
    monkeypatch.setattr(
        ai_repo,
        "get_ai_setting",
        lambda: setting_row(provider="ollama", ollama_model="custom-ollama"),
    )
    monkeypatch.setattr(config, "deepseek_api_key_or_none", lambda: None)
    created = []

    class FakeProvider:
        def __init__(self, **kwargs):
            self.kwargs = kwargs

    class FakeModel:
        def __init__(self, name, provider=None):
            self.name = name
            self.provider = provider
            created.append(self)

    monkeypatch.setattr(agent_model, "OpenAIChatModel", FakeModel)
    monkeypatch.setattr(agent_model, "OllamaProvider", FakeProvider)
    monkeypatch.setattr(agent_model, "OpenAIProvider", FakeProvider)

    first = agent_model.get_model()
    second = agent_model.get_model()

    assert first is second
    assert first.name == "custom-ollama"
    assert first.provider.kwargs["base_url"] == "http://host.docker.internal:11434/v1"
    assert len(created) == 1


def test_get_model_uses_saved_deepseek_settings_and_refreshes(monkeypatch):
    row = setting_row(
        provider="deepseek",
        deepseek_model="deepseek-chat",
        deepseek_api_key="secret-key",
    )
    monkeypatch.setattr(ai_repo, "get_ai_setting", lambda: row)
    monkeypatch.setattr(config, "deepseek_api_key_or_none", lambda: None)

    class FakeProvider:
        def __init__(self, **kwargs):
            self.kwargs = kwargs

    class FakeModel:
        def __init__(self, name, provider=None):
            self.name = name
            self.provider = provider

    monkeypatch.setattr(agent_model, "OpenAIChatModel", FakeModel)
    monkeypatch.setattr(agent_model, "OpenAIProvider", FakeProvider)
    monkeypatch.setattr(agent_model, "OllamaProvider", FakeProvider)

    first = agent_model.get_model()
    assert first.name == "deepseek-chat"
    assert first.provider.kwargs == {
        "base_url": "https://api.deepseek.com",
        "api_key": "secret-key",
    }

    row.deepseek_model = "deepseek-reasoner"
    second = agent_model.get_model()
    assert second is not first
    assert second.name == "deepseek-reasoner"


def test_get_model_requires_deepseek_key(monkeypatch):
    monkeypatch.setattr(
        ai_repo,
        "get_ai_setting",
        lambda: setting_row(provider="deepseek", deepseek_api_key=None),
    )
    monkeypatch.setattr(config, "deepseek_api_key_or_none", lambda: None)

    with pytest.raises(RuntimeError, match="DeepSeek API key"):
        agent_model.get_model()
