from typing import Literal

from pydantic import BaseModel


class SummaryIn(BaseModel):
    level: Literal["medium", "normal"]


class SummaryOut(BaseModel):
    level: str
    summary: str
    cached: bool
