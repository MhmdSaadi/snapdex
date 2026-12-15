import asyncio
import importlib

import pytest

from app.agents.outputs import BatchReview, ImageNote, SummaryResult
from app.models import Shot, Topic

expander_module = importlib.import_module("app.agents.expander")


class FakeResult:
    def __init__(self, output):
        self.output = output


class FakeReviewer:
    def __init__(self, omit_index=None):
        self.calls = []
        self.omit_index = omit_index

    async def run(self, content):
        self.calls.append(content)
        text_items = [item for item in content if isinstance(item, str)]
        numbers = []
        for item in text_items:
            if item.startswith("Screenshot "):
                numbers.append(int(item.split(" ", 1)[1]))
        if self.omit_index == len(numbers) and numbers:
            numbers = numbers[:-1]
        return FakeResult(
            BatchReview(
                images=[
                    ImageNote(index=number, notes=[f"verified note {number}"])
                    for number in numbers
                ]
            )
        )


class FakeExpander:
    def __init__(self, summary="Final summary"):
        self.summary = summary
        self.calls = []

    async def run(self, content):
        self.calls.append(content)
        return FakeResult(SummaryResult(summary=self.summary))


def make_topic(data=None):
    return Topic(
        id=1,
        category="Study",
        topic="AWS",
        data=data
        or {"summary_short": "Short", "items": ["Item"], "benefits": ["Benefit"]},
        dirty=False,
    )


def make_shots(tmp_path, count):
    shots = []
    for index in range(count):
        path = tmp_path / f"shot-{index}.png"
        path.write_bytes(b"image")
        shots.append(
            Shot(
                hash=f"hash-{index}",
                path=str(path),
                topic_id=1,
                data={"title": f"Title {index}", "summary": f"Shot summary {index}"},
            )
        )
    return shots


def test_reviews_every_image_in_batches_then_summarizes(tmp_path, monkeypatch):
    reviewer = FakeReviewer()
    expander = FakeExpander()
    monkeypatch.setattr(expander_module, "reviewer", reviewer)
    monkeypatch.setattr(expander_module, "expander", expander)
    monkeypatch.setattr(expander_module, "load_image", lambda path: b"jpeg")
    shots = make_shots(tmp_path, 10)

    result = asyncio.run(expander_module.expand_summary(make_topic(), shots, "normal"))

    assert result == "Final summary"
    assert len(reviewer.calls) == 2
    assert len(expander.calls) == 1
    final_prompt = "\n".join(expander.calls[0])
    assert "verified note 1" in final_prompt
    assert "verified note 10" in final_prompt
    assert "Verified screenshot notes for all 10 screenshots" in final_prompt


def test_missing_image_aborts_before_summary(tmp_path, monkeypatch):
    reviewer = FakeReviewer()
    expander = FakeExpander()
    monkeypatch.setattr(expander_module, "reviewer", reviewer)
    monkeypatch.setattr(expander_module, "expander", expander)
    shots = make_shots(tmp_path, 1)
    shots[0].path = str(tmp_path / "missing.png")

    with pytest.raises(expander_module.ImageReviewError):
        asyncio.run(expander_module.expand_summary(make_topic(), shots, "medium"))

    assert reviewer.calls == []
    assert expander.calls == []


def test_unreadable_image_aborts(tmp_path, monkeypatch):
    reviewer = FakeReviewer()
    expander = FakeExpander()
    monkeypatch.setattr(expander_module, "reviewer", reviewer)
    monkeypatch.setattr(expander_module, "expander", expander)

    def fail_load(path):
        raise OSError("corrupt image")

    monkeypatch.setattr(expander_module, "load_image", fail_load)
    shots = make_shots(tmp_path, 1)

    with pytest.raises(expander_module.ImageReviewError):
        asyncio.run(expander_module.expand_summary(make_topic(), shots, "medium"))

    assert expander.calls == []


def test_retries_when_agent_omits_screenshot_index(tmp_path, monkeypatch):
    reviewer = FakeReviewer(omit_index=2)
    expander = FakeExpander()
    monkeypatch.setattr(expander_module, "reviewer", reviewer)
    monkeypatch.setattr(expander_module, "expander", expander)
    monkeypatch.setattr(expander_module, "load_image", lambda path: b"jpeg")
    shots = make_shots(tmp_path, 2)

    with pytest.raises(expander_module.ImageReviewError):
        asyncio.run(expander_module.expand_summary(make_topic(), shots, "medium"))

    assert len(reviewer.calls) == expander_module.MAX_REVIEW_ATTEMPTS
    assert expander.calls == []


def test_no_shots_summarizes_from_stored_notes(monkeypatch):
    reviewer = FakeReviewer()
    expander = FakeExpander("Stored summary")
    monkeypatch.setattr(expander_module, "reviewer", reviewer)
    monkeypatch.setattr(expander_module, "expander", expander)

    result = asyncio.run(expander_module.expand_summary(make_topic(), [], "medium"))

    assert result == "Stored summary"
    assert reviewer.calls == []
    assert "Verified screenshot notes for all 0 screenshots" in expander.calls[0][2]
