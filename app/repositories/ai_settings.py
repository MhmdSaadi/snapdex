from ..core.db import session_scope
from ..models import AiSetting

AI_SETTINGS_ID = 1


def get_ai_setting() -> AiSetting | None:
    with session_scope() as session:
        return session.get(AiSetting, AI_SETTINGS_ID)


def save_ai_setting(
    provider: str,
    ollama_base_url: str,
    ollama_model: str,
    deepseek_base_url: str,
    deepseek_model: str,
    deepseek_api_key: str | None,
) -> AiSetting:
    with session_scope() as session:
        values = {
            "provider": provider,
            "ollama_base_url": ollama_base_url,
            "ollama_model": ollama_model,
            "deepseek_base_url": deepseek_base_url,
            "deepseek_model": deepseek_model,
            "deepseek_api_key": deepseek_api_key,
        }
        row = session.get(AiSetting, AI_SETTINGS_ID)
        if row is None:
            row = AiSetting(id=AI_SETTINGS_ID, **values)
        else:
            for key, value in values.items():
                setattr(row, key, value)
        session.add(row)
        session.commit()
        session.refresh(row)
        return row
