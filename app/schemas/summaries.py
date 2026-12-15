from typing import Literal

from pydantic import BaseModel


class SummaryIn(BaseModel):
    level: Literal["medium", "normal"]
    delete_images: bool = False


class SummaryOut(BaseModel):
    level: str
    summary: str
    cached: bool
    deleted_images: int = 0
    images_deleted: bool = False
