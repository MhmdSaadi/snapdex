from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.ollama import OllamaProvider
from pydantic_ai.providers.openai import OpenAIProvider

from ..core import config

if config.ai_provider() == "deepseek":
    model = OpenAIChatModel(
        config.deepseek_model(),
        provider=OpenAIProvider(
            base_url=config.deepseek_base_url(),
            api_key=config.deepseek_api_key(),
        ),
    )
else:
    model = OpenAIChatModel(
        config.ollama_model(),
        provider=OllamaProvider(base_url=config.ollama_base_url()),
    )
