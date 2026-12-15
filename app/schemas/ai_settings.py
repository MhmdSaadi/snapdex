from typing import Literal

from pydantic import BaseModel, Field


class AISettingsIn(BaseModel):
    provider: Literal["ollama", "deepseek"]
    ollamaBaseUrl: str = Field(min_length=1)
    ollamaModel: str = Field(min_length=1)
    deepseekBaseUrl: str = Field(min_length=1)
    deepseekModel: str = Field(min_length=1)
    deepseekApiKey: str | None = None
    clearDeepseekApiKey: bool = False


class AISettingsOut(BaseModel):
    provider: Literal["ollama", "deepseek"]
    ollamaBaseUrl: str
    ollamaModel: str
    deepseekBaseUrl: str
    deepseekModel: str
    hasDeepseekApiKey: bool
