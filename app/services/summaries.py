import asyncio

from .. import agents
from ..repositories import shots as shot_repo
from ..repositories import topics as topic_repo

SUMMARY_FIELDS = {"medium": "summary_medium", "normal": "summary"}
_locks = {}


class TopicNotFoundError(Exception):
    pass


class SummaryBusyError(Exception):
    pass


class SummaryGenerationError(Exception):
    pass


def _lock_for(topic_id, level):
    key = (topic_id, level)
    lock = _locks.get(key)
    if lock is None:
        lock = asyncio.Lock()
        _locks[key] = lock
    return lock


def _cached(data, level):
    value = (data or {}).get(SUMMARY_FIELDS[level])
    if isinstance(value, str) and value.strip():
        return value.strip()
    return None


async def get_or_generate(topic_id: int, level: str) -> dict:
    if level not in SUMMARY_FIELDS:
        raise ValueError(f"Unknown summary level: {level}")

    topic = topic_repo.get_topic(topic_id)
    if not topic:
        raise TopicNotFoundError()
    cached = _cached(topic.data, level)
    if cached:
        return {"level": level, "summary": cached, "cached": True}

    async with _lock_for(topic_id, level):
        topic = topic_repo.get_topic(topic_id)
        if not topic:
            raise TopicNotFoundError()
        cached = _cached(topic.data, level)
        if cached:
            return {"level": level, "summary": cached, "cached": True}
        if topic.dirty:
            raise SummaryBusyError()

        shots = shot_repo.list_shots_for_topic(topic_id)
        try:
            summary = await agents.expand_summary(topic, shots, level)
        except Exception as error:
            raise SummaryGenerationError() from error
        if not summary:
            raise SummaryGenerationError()

        if not topic_repo.set_topic_summary(topic_id, level, summary):
            raise SummaryBusyError()
        return {"level": level, "summary": summary, "cached": False}
