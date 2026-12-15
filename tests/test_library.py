from app.models import Setting, Shot, Topic
from app.repositories import settings as settings_repo
from app.repositories import shots as shot_repo
from app.repositories import topics as topic_repo
from app.services import library, scanner


def test_overview_groups_shots_and_categories(monkeypatch):
    topics = [
        Topic(
            id=1,
            category="Study",
            topic="AWS",
            data={
                "summary": "Full summary",
                "summary_short": "Short",
                "summary_medium": "Medium",
                "benefits": ["Benefit"],
                "items": ["Item"],
            },
            dirty=False,
        ),
        Topic(
            id=2,
            category="Work",
            topic="Notes",
            data=None,
            dirty=False,
        ),
    ]
    shots = [
        Shot(
            hash="aaa",
            path="/shots/1.png",
            topic_id=1,
            data={"title": "IAM", "purpose": "p", "benefit": "b"},
        ),
        Shot(
            hash="bbb",
            path="/shots/2.png",
            topic_id=None,
            data={},
        ),
    ]
    settings_row = Setting(id=1, hours=6, last_run=0)
    monkeypatch.setattr(topic_repo, "list_topics_ordered_by_name", lambda: topics)
    monkeypatch.setattr(shot_repo, "list_shots", lambda: shots)
    monkeypatch.setattr(settings_repo, "get_settings", lambda: settings_row)
    monkeypatch.setattr(scanner.lock, "locked", lambda: False)
    monkeypatch.setattr(scanner, "state", {"errors": ["one error"]})

    result = library.overview()

    assert result["stats"] == {"topics": 2, "shots": 2, "categories": 2}
    assert result["hours"] == 6
    assert result["lastRun"] is None
    assert result["scanning"] is False
    assert result["errors"] == ["one error"]
    assert result["categories"] == [
        {"name": "Study", "count": 1},
        {"name": "Work", "count": 1},
    ]

    aws = result["topics"][0]
    assert aws["category"] == "Study"
    assert aws["summary"] == "Full summary"
    assert aws["summaryShort"] == "Short"
    assert aws["summaryMedium"] == "Medium"
    assert aws["shots"] == [
        {"hash": "aaa", "title": "IAM", "purpose": "p", "benefit": "b"}
    ]
    notes = result["topics"][1]
    assert notes["summary"] is None
    assert notes["items"] == []
    assert notes["shots"] == []


def test_overview_formats_last_run(monkeypatch):
    monkeypatch.setattr(topic_repo, "list_topics_ordered_by_name", lambda: [])
    monkeypatch.setattr(shot_repo, "list_shots", lambda: [])
    monkeypatch.setattr(
        settings_repo,
        "get_settings",
        lambda: Setting(id=1, hours=24, last_run=0),
    )
    monkeypatch.setattr(scanner.lock, "locked", lambda: False)
    monkeypatch.setattr(scanner, "state", {"errors": []})

    assert library.overview()["lastRun"] is None

    monkeypatch.setattr(
        settings_repo,
        "get_settings",
        lambda: Setting(id=1, hours=24, last_run=1_700_000_000),
    )
    assert library.overview()["lastRun"] == "2023-11-14T22:13:20+00:00"
