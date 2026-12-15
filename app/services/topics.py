from pathlib import Path

from ..models import Shot
from ..repositories import shots as shot_repo
from ..repositories import topics as topic_repo
from . import scanner


class TopicNotFoundError(Exception):
    pass


class ScanInProgressError(Exception):
    pass


class InvalidImagePathError(Exception):
    pass


class ImageDeleteError(Exception):
    pass


def _remove_empty_dirs(path: Path, root: Path) -> None:
    current = path.parent
    while current != root and current.is_relative_to(root):
        try:
            current.rmdir()
        except OSError:
            break
        current = current.parent


def resolve_image_paths(shots: list[Shot]) -> list[Path]:
    root = scanner.ROOT.resolve()
    paths: list[Path] = []
    for shot in shots:
        try:
            resolved = Path(shot.path).resolve()
        except OSError as error:
            raise InvalidImagePathError() from error
        if not resolved.is_relative_to(root):
            raise InvalidImagePathError()
        paths.append(resolved)
    return list(dict.fromkeys(paths))


def delete_safe_files(paths: list[Path], root: Path, strict: bool = True) -> int:
    deleted_images = 0
    for path in paths:
        if not path.exists():
            continue
        try:
            path.unlink()
        except OSError as error:
            if strict:
                raise ImageDeleteError() from error
            continue
        deleted_images += 1
    for path in paths:
        _remove_empty_dirs(path, root)
    return deleted_images


def delete_topic(topic_id: int, delete_images: bool = False) -> dict:
    if scanner.lock.locked():
        raise ScanInProgressError()
    topic = topic_repo.get_topic(topic_id)
    if not topic:
        raise TopicNotFoundError()

    shots = shot_repo.list_shots_for_topic(topic_id)
    if not delete_images:
        topic_repo.delete_topic_records(
            topic_id,
            [(shot.hash, shot.path) for shot in shots],
        )
        return {
            "deleted": True,
            "deleted_images": 0,
            "ignored_images": len(shots),
        }

    root = scanner.ROOT.resolve()
    paths = resolve_image_paths(shots)
    deleted_images = delete_safe_files(paths, root)
    topic_repo.delete_topic_records(topic_id)
    return {
        "deleted": True,
        "deleted_images": deleted_images,
        "ignored_images": 0,
    }


def archive_topic_images(topic_id: int, shots: list[Shot]) -> int:
    root = scanner.ROOT.resolve()
    paths = resolve_image_paths(shots)
    archived = topic_repo.archive_topic_images(
        topic_id,
        [(shot.hash, shot.path) for shot in shots],
    )
    if not archived:
        raise TopicNotFoundError()
    return delete_safe_files(paths, root, strict=False)
