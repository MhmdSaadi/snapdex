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
        "deleted_images": 0,
        "images_deleted": False,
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
        "deleted_images": 0,
        "images_deleted": False,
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


def test_delete_images_archives_topic_after_summary(monkeypatch):
    row = topic_row(
        topic_id=106,
        data={"summary_short": "Short", "summary_medium": "Existing"},
    )
    shots = ["shot-1"]
    monkeypatch.setattr(topic_repo, "get_topic", lambda topic_id: row)
    monkeypatch.setattr(shot_repo, "list_shots_for_topic", lambda topic_id: shots)
    monkeypatch.setattr(
        summaries.topic_service, "resolve_image_paths", lambda loaded: []
    )

    async def fake_expand(topic, loaded, level):
        return "New summary"

    archived = []

    def fake_archive(topic_id, loaded):
        archived.append((topic_id, loaded))
        return 3

    monkeypatch.setattr(agents, "expand_summary", fake_expand)
    monkeypatch.setattr(topic_repo, "set_topic_summary", lambda *args: True)
    monkeypatch.setattr(summaries.topic_service, "archive_topic_images", fake_archive)

    result = run(summaries.get_or_generate(106, "normal", delete_images=True))

    assert result["summary"] == "New summary"
    assert result["deleted_images"] == 3
    assert result["images_deleted"] is True
    assert archived == [(106, shots)]


def test_delete_images_does_not_archive_on_generation_failure(monkeypatch):
    row = topic_row(topic_id=107, data={"summary_short": "Short"})
    shots = ["shot-1"]
    monkeypatch.setattr(topic_repo, "get_topic", lambda topic_id: row)
    monkeypatch.setattr(shot_repo, "list_shots_for_topic", lambda topic_id: shots)
    monkeypatch.setattr(
        summaries.topic_service, "resolve_image_paths", lambda loaded: []
    )

    async def fail(topic, loaded, level):
        raise RuntimeError("provider down")

    archived = []
    monkeypatch.setattr(agents, "expand_summary", fail)
    monkeypatch.setattr(
        summaries.topic_service,
        "archive_topic_images",
        lambda *args: archived.append(args),
    )

    with pytest.raises(summaries.SummaryGenerationError):
        run(summaries.get_or_generate(107, "medium", delete_images=True))

    assert archived == []


def test_cached_summary_does_not_delete_images(monkeypatch):
    row = topic_row(
        topic_id=108,
        data={"summary_short": "Short", "summary_medium": "Saved"},
    )
    monkeypatch.setattr(topic_repo, "get_topic", lambda topic_id: row)
    archived = []
    monkeypatch.setattr(
        summaries.topic_service,
        "archive_topic_images",
        lambda *args: archived.append(args),
    )

    result = run(summaries.get_or_generate(108, "medium", delete_images=True))

    assert result["cached"] is True
    assert result["deleted_images"] == 0
    assert archived == []
