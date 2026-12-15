from sqlmodel import Field, SQLModel


class AiSetting(SQLModel, table=True):
    __tablename__ = "ai_settings"

    id: int | None = Field(default=None, primary_key=True)
    provider: str = Field(default="ollama")
    ollama_base_url: str
    ollama_model: str
    deepseek_base_url: str
    deepseek_model: str
    deepseek_api_key: str | None = Field(default=None)
