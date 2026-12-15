import asyncio
import hashlib
import re
import shutil
import time
from pathlib import Path

from .. import agents
from ..core import config
from ..models import Topic
from ..repositories import ignored as ignored_repo
from ..repositories import settings as settings_repo
from ..repositories import shots as shot_repo
from ..repositories import topics as topic_repo

ROOT = config.screenshot_root()
state: dict[str, list[str]] = {"errors": []}
lock = asyncio.Lock()


def safe(name: object) -> str:
    return (
        re.sub(r"\s+", " ", re.sub(r"[^\w\- ]", "", str(name))).strip()[:40]
        or "General"
    )


def folder(category: str, topic: str) -> Path:
    return ROOT / "Organized" / category / topic


def relocate(path: Path, key: str, category: str, topic: str) -> Path:
    target_dir = folder(category, topic)
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / path.name
    if target.resolve() != path.resolve():
        if target.exists():
            target = target_dir / f"{path.stem}-{key}{path.suffix}"
        shutil.move(str(path), str(target))
    return target


async def resolve_topic(shot: dict) -> Topic:
    category, topic = safe(shot["category"]), safe(shot["topic"])
    topics = topic_repo.list_topics()
    for t in topics:
        if t.category.lower() == category.lower() and t.topic.lower() == topic.lower():
            if t.id is not None:
                topic_repo.mark_dirty(t.id)
            return t
    existing = [f"{t.category}/{t.topic}" for t in topics]
    match = await agents.match_topic(category, topic, existing)
    if match:
        for t in topics:
            if f"{t.category}/{t.topic}".lower() == match.lower():
                if t.id is not None:
                    topic_repo.mark_dirty(t.id)
                return t
    return topic_repo.create_topic(category, topic)


async def add(path: Path, key: str) -> None:
    topics = topic_repo.list_topics()
    existing = [f"{t.category}/{t.topic}" for t in topics]
    shot = await agents.read(path, existing)
    row = await resolve_topic(shot)
    shot["category"], shot["topic"] = row.category, row.topic
    target = relocate(path, key, row.category, row.topic)
    shot_repo.upsert_shot(key, str(target), row.id, shot)


def merge_topic(src_id: int, dst_id: int) -> None:
    dst = topic_repo.get_topic(dst_id)
    if not dst or src_id == dst_id:
        return
    src_folder = None
    for s in shot_repo.list_shots_for_topic(src_id):
        p = Path(s.path)
        src_folder = p.parent
        target = relocate(p, s.hash, dst.category, dst.topic) if p.exists() else p
        shot_repo.update_shot_topic_path(s.hash, dst_id, str(target))
    topic_repo.delete_topic(src_id)
    topic_repo.mark_dirty(dst_id)
    if src_folder and src_folder.exists():
        try:
            src_folder.rmdir()
            src_folder.parent.rmdir()
        except OSError:
            pass


async def consolidate_topics() -> None:
    topics = topic_repo.list_topics_ordered_by_name()
    if len(topics) < 2:
        return
    existing = [f"{t.category}/{t.topic}" for t in topics]
    by_name = {f"{t.category}/{t.topic}".lower(): t for t in topics}
    for canonical, duplicates in await agents.consolidate(existing):
        sources = [by_name[d.lower()] for d in duplicates if d.lower() in by_name]
        sources = [
            t for t in sources if t.id is not None and topic_repo.get_topic(t.id)
        ]
        if not sources:
            continue
        keep = by_name.get(canonical.lower())
        if keep and keep.id is not None and topic_repo.get_topic(keep.id):
            keep_id = keep.id
        else:
            category, topic = canonical.split("/", 1)
            category, topic = safe(category), safe(topic)
            if not category or not topic:
                continue
            keep_id = topic_repo.create_topic(category, topic).id
            if keep_id is None:
                continue
        for src in sources:
            if (
                src.id is not None
                and src.id != keep_id
                and topic_repo.get_topic(src.id)
            ):
                merge_topic(src.id, keep_id)


async def merge_dirty() -> None:
    for t in topic_repo.list_dirty_topics():
        if t.id is None:
            continue
        try:
            shots = shot_repo.list_shots_for_topic(t.id)
            notes = [s.data for s in shots if s.data]
            if not notes:
                continue
            topic_repo.set_topic_data(t.id, await agents.merge(notes))
        except Exception as e:
            state["errors"].append(f"{t.topic}: {e}")


async def scan() -> None:
    if lock.locked():
        return
    async with lock:
        state["errors"] = []
        ignored = ignored_repo.list_ignored_hashes()
        known = {s.hash: s for s in shot_repo.list_known_shots()}
        seen, complete, added = set(), True, False
        for path in sorted(ROOT.rglob("*")):
            if path.name.startswith(".") or path.suffix.lower() not in {
                ".png",
                ".jpg",
                ".jpeg",
            }:
                continue
            try:
                key = hashlib.sha256(path.read_bytes()).hexdigest()[:20]
                if key in ignored:
                    continue
                if key in known:
                    if not Path(known[key].path).exists():
                        shot_repo.update_shot_path(key, str(path))
                elif key not in seen:
                    await add(path, key)
                    added = True
                seen.add(key)
            except Exception as e:
                complete = False
                state["errors"].append(f"{path.name}: {e}")
        if seen and complete:  # forget deleted or edited screenshots
            for key in known.keys() - seen:
                shot_repo.delete_shot(key)
                if known[key].topic_id is not None:
                    topic_repo.mark_dirty(known[key].topic_id)
        topic_repo.delete_orphan_topics()
        if added:
            await consolidate_topics()
        await merge_dirty()
        settings_repo.set_last_run(time.time())


async def scheduler() -> None:
    while True:
        try:
            s = settings_repo.get_settings()
            if s is not None and time.time() - (s.last_run or 0) >= s.hours * 3600:
                await scan()
        except Exception as e:
            state["errors"] = [str(e)]
        await asyncio.sleep(60)
