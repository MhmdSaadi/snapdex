from pydantic import BaseModel


class TopicShotOut(BaseModel):
    hash: str
    title: str
    purpose: str
    benefit: str


class TopicOut(BaseModel):
    id: int
    category: str
    topic: str
    summary: str | None
    summaryShort: str | None
    summaryMedium: str | None
    benefits: list[str]
    items: list[str]
    shots: list[TopicShotOut]
    imagesDeleted: bool


class CategoryOut(BaseModel):
    name: str
    count: int


class StatsOut(BaseModel):
    topics: int
    shots: int
    categories: int


class OverviewOut(BaseModel):
    topics: list[TopicOut]
    categories: list[CategoryOut]
    stats: StatsOut
    hours: float
    lastRun: str | None
    scanning: bool
    errors: list[str]
