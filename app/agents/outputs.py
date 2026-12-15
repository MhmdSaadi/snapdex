from pydantic import BaseModel


class Shot(BaseModel):
    category: str
    topic: str
    title: str
    purpose: str
    benefit: str
    summary: str
    items: list[str]


class TopicCore(BaseModel):
    summary_short: str
    items: list[str]
    benefits: list[str]


class SummaryResult(BaseModel):
    summary: str


class ImageNote(BaseModel):
    index: int
    notes: list[str]


class BatchReview(BaseModel):
    images: list[ImageNote]


class TopicMatch(BaseModel):
    match: str


class MergePlan(BaseModel):
    groups: list[list[str]]
