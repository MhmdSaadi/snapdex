from pydantic import BaseModel, Field


class SettingsIn(BaseModel):
    hours: float = Field(ge=1, le=168)


class SettingsOut(BaseModel):
    hours: float
