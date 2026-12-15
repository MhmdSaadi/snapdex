import asyncio

import pytest

from app import agents
from app.models import Topic
from app.repositories import shots as shot_repo
from app.repositories import topics as topic_repo
from app.services import summaries


def run(coro):
    return asyncio.run(coro)


def topic_row(topic_id=1, data=None, dirty=False):
    return Topic(
        id=topic_id,
        category="Work",
        topic="AWS",
        data=data or {},
        dirty=dirty,
    )


def test_returns_cached_summary_without_generation(monkeypatch):
    row = topic_row(
        topic_id=101,
        data={
            "summary_short": "Short",
            "summary_medium": "Saved medium summary",
            "items": [],
            "benefits": [],
        },
    )
    monkeypatch.setattr(topic_repo, "get_topic", lambda topic_id: row)

    async def fail(*args):
        raise AssertionError("cached summary should not call the agent")

    monkeypatch.setattr(agents, "expand_summary", fail)

    result = run(summaries.get_or_generate(101, "medium"))

    assert result == {
        "level": "medium",
        "summary": "Saved medium summary",
        "cached": True,
    }


def test_generates_and_saves_missing_summary(monkeypatch):
    row = topic_row(
        topic_id=102,
        data={"summary_short": "Short", "items": [], "benefits": []},
    )
    monkeypatch.setattr(topic_repo, "get_topic", lambda topic_id: row)
    monkeypatch.setattr(shot_repo, "list_shots_for_topic", lambda topic_id: [])

    async def fake_expand(topic, shots, level):
        assert topic.id == 102
        assert shots == []
        assert level == "normal"
        return "Generated normal summary"

    monkeypatch.setattr(agents, "expand_summary", fake_expand)

    saved = []

    def fake_save(topic_id, level, summary):
        saved.append((topic_id, level, summary))
        return True

    monkeypatch.setattr(topic_repo, "set_topic_summary", fake_save)

    result = run(summaries.get_or_generate(102, "normal"))

    assert result == {
        "level": "normal",
        "summary": "Generated normal summary",
        "cached": False,
    }
    assert saved == [(102, "normal", "Generated normal summary")]


def test_dirty_topic_returns_busy(monkeypatch):
    row = topic_row(topic_id=103, data={"summary_short": "Short"}, dirty=True)
    monkeypatch.setattr(topic_repo, "get_topic", lambda topic_id: row)

    with pytest.raises(summaries.SummaryBusyError):
        run(summaries.get_or_generate(103, "medium"))


def test_generation_failure_is_wrapped(monkeypatch):
    row = topic_row(topic_id=104, data={"summary_short": "Short"})
    monkeypatch.setattr(topic_repo, "get_topic", lambda topic_id: row)
    monkeypatch.setattr(shot_repo, "list_shots_for_topic", lambda topic_id: [])

    async def fail(topic, shots, level):
        raise RuntimeError("provider down")

    monkeypatch.setattr(agents, "expand_summary", fail)

    with pytest.raises(summaries.SummaryGenerationError):
        run(summaries.get_or_generate(104, "medium"))


def test_rejects_unknown_level():
    with pytest.raises(ValueError):
        run(summaries.get_or_generate(105, "short"))
