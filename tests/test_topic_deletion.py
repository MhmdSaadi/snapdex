import asyncio
import hashlib

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.models import Shot, Topic
from app.repositories import shots as shot_repo
from app.repositories import topics as topic_repo
from app.routes import topics as topics_route
from app.services import scanner
from app.services import topics as topic_service


def topic_row(topic_id=1):
    return Topic(id=topic_id, category="Study", topic="AWS", data={}, dirty=False)


def test_delete_topic_keeps_images_and_ignores_hashes(tmp_path, monkeypatch):
    monkeypatch.setattr(scanner, "ROOT", tmp_path)
    monkeypatch.setattr(scanner.lock, "locked", lambda: False)
    image = tmp_path / "one.png"
    image.write_bytes(b"image")
    missing = tmp_path / "missing.png"
    shots = [
        Shot(hash="hash-1", path=str(image), topic_id=1),
        Shot(hash="hash-2", path=str(missing), topic_id=1),
    ]
    monkeypatch.setattr(topic_repo, "get_topic", lambda topic_id: topic_row())
    monkeypatch.setattr(shot_repo, "list_shots_for_topic", lambda topic_id: shots)
    records = []
    monkeypatch.setattr(
        topic_repo,
        "delete_topic_records",
        lambda topic_id, ignored_shots=None: records.append((topic_id, ignored_shots)),
    )

    result = topic_service.delete_topic(1, delete_images=False)

    assert image.exists()
    assert result == {"deleted": True, "deleted_images": 0, "ignored_images": 2}
    assert records == [(1, [("hash-1", str(image)), ("hash-2", str(missing))])]


def test_delete_topic_deletes_image_files_and_empty_dirs(tmp_path, monkeypatch):
    monkeypatch.setattr(scanner, "ROOT", tmp_path)
    monkeypatch.setattr(scanner.lock, "locked", lambda: False)
    topic_dir = tmp_path / "Organized" / "Study" / "AWS"
    topic_dir.mkdir(parents=True)
    image = topic_dir / "one.png"
    image.write_bytes(b"image")
    shots = [Shot(hash="hash-1", path=str(image), topic_id=1)]
    monkeypatch.setattr(topic_repo, "get_topic", lambda topic_id: topic_row())
    monkeypatch.setattr(shot_repo, "list_shots_for_topic", lambda topic_id: shots)
    records = []
    monkeypatch.setattr(
        topic_repo,
        "delete_topic_records",
        lambda topic_id, ignored_shots=None: records.append((topic_id, ignored_shots)),
    )

    result = topic_service.delete_topic(1, delete_images=True)

    assert not image.exists()
    assert not topic_dir.exists()
    assert result == {"deleted": True, "deleted_images": 1, "ignored_images": 0}
    assert records == [(1, None)]


def test_delete_topic_rejects_path_outside_root(tmp_path, monkeypatch):
    root = tmp_path / "screenshots"
    root.mkdir()
    monkeypatch.setattr(scanner, "ROOT", root)
    monkeypatch.setattr(scanner.lock, "locked", lambda: False)
    outside = tmp_path / "outside.png"
    outside.write_bytes(b"image")
    shots = [Shot(hash="hash-1", path=str(outside), topic_id=1)]
    monkeypatch.setattr(topic_repo, "get_topic", lambda topic_id: topic_row())
    monkeypatch.setattr(shot_repo, "list_shots_for_topic", lambda topic_id: shots)

    with pytest.raises(topic_service.InvalidImagePathError):
        topic_service.delete_topic(1, delete_images=True)

    assert outside.exists()


def test_delete_topic_missing_topic(monkeypatch):
    monkeypatch.setattr(scanner.lock, "locked", lambda: False)
    monkeypatch.setattr(topic_repo, "get_topic", lambda topic_id: None)

    with pytest.raises(topic_service.TopicNotFoundError):
        topic_service.delete_topic(99)


def test_delete_topic_scan_in_progress(monkeypatch):
    monkeypatch.setattr(scanner.lock, "locked", lambda: True)

    with pytest.raises(topic_service.ScanInProgressError):
        topic_service.delete_topic(1)


def test_scan_skips_ignored_images(tmp_path, monkeypatch):
    monkeypatch.setattr(scanner, "ROOT", tmp_path)
    image = tmp_path / "ignored.png"
    image.write_bytes(b"ignored-image")
    key = hashlib.sha256(b"ignored-image").hexdigest()[:20]
    monkeypatch.setattr(scanner.ignored_repo, "list_ignored_hashes", lambda: {key})
    monkeypatch.setattr(shot_repo, "list_known_shots", lambda: [])
    added = []

    async def fake_add(path, key):
        added.append((path, key))

    async def noop():
        return None

    monkeypatch.setattr(scanner, "add", fake_add)
    monkeypatch.setattr(scanner, "consolidate_topics", noop)
    monkeypatch.setattr(scanner, "merge_dirty", noop)
    monkeypatch.setattr(scanner.topic_repo, "delete_orphan_topics", lambda: None)
    monkeypatch.setattr(scanner.settings_repo, "set_last_run", lambda timestamp: None)

    asyncio.run(scanner.scan())

    assert added == []


def test_delete_topic_route(monkeypatch):
    app = FastAPI()
    app.include_router(topics_route.router)
    client = TestClient(app)
    monkeypatch.setattr(
        topic_service,
        "delete_topic",
        lambda topic_id, delete_images: {
            "deleted": True,
            "deleted_images": 2 if delete_images else 0,
            "ignored_images": 0 if delete_images else 2,
        },
    )

    response = client.request("DELETE", "/api/topics/4", json={"delete_images": True})

    assert response.status_code == 200
    assert response.json() == {
        "deleted": True,
        "deleted_images": 2,
        "ignored_images": 0,
    }


def test_archive_topic_images_deletes_files_and_marks_topic(tmp_path, monkeypatch):
    monkeypatch.setattr(scanner, "ROOT", tmp_path)
    image = tmp_path / "Organized" / "Study" / "AWS" / "one.png"
    image.parent.mkdir(parents=True)
    image.write_bytes(b"image")
    shots = [Shot(hash="hash-1", path=str(image), topic_id=1)]
    archived = []
    monkeypatch.setattr(
        topic_repo,
        "archive_topic_images",
        lambda topic_id, ignored: archived.append((topic_id, ignored)) or True,
    )

    deleted = topic_service.archive_topic_images(1, shots)

    assert deleted == 1
    assert not image.exists()
    assert archived == [(1, [("hash-1", str(image))])]


def test_delete_orphan_topics_keeps_archived_topics():
    from sqlalchemy.dialects import postgresql

    class FakeSession:
        statement = None

        def execute(self, statement):
            self.statement = statement

        def commit(self):
            pass

    class FakeScope:
        def __enter__(self):
            self.session = FakeSession()
            return self.session

        def __exit__(self, *args):
            return False

    scope = FakeScope()
    original = topic_repo.session_scope
    topic_repo.session_scope = lambda: scope
    try:
        topic_repo.delete_orphan_topics()
    finally:
        topic_repo.session_scope = original

    sql = str(
        scope.session.statement.compile(
            dialect=postgresql.dialect(), compile_kwargs={"literal_binds": True}
        )
    )
    assert "images_deleted" in sql
    assert "NOT" in sql
