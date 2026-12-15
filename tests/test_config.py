import pytest

from app.core import config


def test_deepseek_api_key_returns_value(monkeypatch):
    monkeypatch.setenv("DEEPSEEK_API_KEY", "secret")
    assert config.deepseek_api_key() == "secret"


def test_deepseek_api_key_rejects_missing_value(monkeypatch):
    monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="DEEPSEEK_API_KEY"):
        config.deepseek_api_key()
