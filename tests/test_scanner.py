import asyncio
from pathlib import Path

from app.models import Shot
from app.repositories import settings as settings_repo
from app.repositories import shots as shot_repo
from app.services import scanner


def test_safe_sanitizes_names():
    assert scanner.safe("  AWS: IAM / VPC  ") == "AWS IAM VPC"
    assert scanner.safe("a" * 100) == "a" * 40
    assert scanner.safe("!!!") == "General"


def test_relocate_moves_file_and_avoids_collisions(tmp_path, monkeypatch):
    monkeypatch.setattr(scanner, "ROOT", tmp_path)
    source = tmp_path / "inbox" / "shot.png"
    source.parent.mkdir(parents=True)
    source.write_bytes(b"one")

    moved = scanner.relocate(source, "key1", "Study", "AWS")

    assert moved == tmp_path / "Organized" / "Study" / "AWS" / "shot.png"
    assert moved.read_bytes() == b"one"
    assert not source.exists()

    second = tmp_path / "inbox" / "shot.png"
    second.write_bytes(b"two")
    collision = scanner.relocate(second, "key2", "Study", "AWS")

    assert collision == (tmp_path / "Organized" / "Study" / "AWS" / "shot-key2.png")
    assert collision.read_bytes() == b"two"


def test_scan_adds_new_images_and_updates_last_run(tmp_path, monkeypatch):
    monkeypatch.setattr(scanner, "ROOT", tmp_path)
    image = tmp_path / "new.png"
    image.write_bytes(b"image-bytes")
    monkeypatch.setattr(shot_repo, "list_known_shots", lambda: [])
    monkeypatch.setattr(scanner.ignored_repo, "list_ignored_hashes", lambda: set())

    added = []

    async def fake_add(path: Path, key: str):
        added.append((path, key))

    async def noop():
        return None

    last_runs = []
    monkeypatch.setattr(scanner, "add", fake_add)
    monkeypatch.setattr(scanner, "consolidate_topics", noop)
    monkeypatch.setattr(scanner, "merge_dirty", noop)
    monkeypatch.setattr(scanner.topic_repo, "delete_orphan_topics", lambda: None)
    monkeypatch.setattr(scanner.topic_repo, "mark_dirty", lambda topic_id: None)
    monkeypatch.setattr(
        settings_repo, "set_last_run", lambda timestamp: last_runs.append(timestamp)
    )

    asyncio.run(scanner.scan())

    assert len(added) == 1
    assert added[0][0] == image
    assert len(added[0][1]) == 20
    assert len(last_runs) == 1
    assert scanner.state["errors"] == []


def test_scan_removes_deleted_images_when_complete(tmp_path, monkeypatch):
    monkeypatch.setattr(scanner, "ROOT", tmp_path)
    (tmp_path / "still.png").write_bytes(b"still")
    known = [
        Shot(hash="keep", path=str(tmp_path / "still.png"), topic_id=1),
        Shot(hash="gone", path=str(tmp_path / "gone.png"), topic_id=2),
    ]
    monkeypatch.setattr(shot_repo, "list_known_shots", lambda: known)
    monkeypatch.setattr(scanner.ignored_repo, "list_ignored_hashes", lambda: set())
    monkeypatch.setattr(shot_repo, "update_shot_path", lambda key, path: None)

    deleted = []
    marked = []

    async def noop():
        return None

    monkeypatch.setattr(shot_repo, "delete_shot", deleted.append)
    monkeypatch.setattr(
        scanner.topic_repo, "mark_dirty", lambda topic_id: marked.append(topic_id)
    )
    monkeypatch.setattr(scanner.topic_repo, "delete_orphan_topics", lambda: None)
    monkeypatch.setattr(scanner, "consolidate_topics", noop)
    monkeypatch.setattr(scanner, "merge_dirty", noop)
    monkeypatch.setattr(settings_repo, "set_last_run", lambda timestamp: None)

    import hashlib

    keep_key = hashlib.sha256(b"still").hexdigest()[:20]
    known[0].hash = keep_key

    asyncio.run(scanner.scan())

    assert deleted == ["gone"]
    assert marked == [2]
