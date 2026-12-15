from pathlib import Path

from .. import agents
from ..core.db import init
from ..repositories import shots as shot_repo
from ..repositories import topics as topic_repo
from . import scanner


async def run() -> None:
    init()
    async with scanner.lock:
        scanner.state["errors"] = []
        rows = shot_repo.list_shots()
        print(f"re-analyzing {len(rows)} screenshots")
        for row in rows:
            path = Path(row.path)
            try:
                if not path.exists():
                    scanner.state["errors"].append(f"{path.name}: file missing")
                    continue
                topics = topic_repo.list_topics()
                existing = [f"{t.category}/{t.topic}" for t in topics]
                shot = await agents.read(path, existing)
                trow = await scanner.resolve_topic(shot)
                shot["category"], shot["topic"] = trow.category, trow.topic
                target = scanner.relocate(path, row.hash, trow.category, trow.topic)
                shot_repo.update_shot(row.hash, str(target), trow.id, shot)
                if row.topic_id is not None:
                    topic_repo.mark_dirty(row.topic_id)
                print(
                    f"ok {path.name} -> {trow.category}/{trow.topic}",
                    flush=True,
                )
            except Exception as e:
                scanner.state["errors"].append(f"{path.name}: {e}")
                print(f"fail {path.name}: {e}", flush=True)
        topic_repo.delete_orphan_topics()
        print("consolidating topics", flush=True)
        await scanner.consolidate_topics()
        topic_repo.mark_all_dirty()
        print("merging groups", flush=True)
        await scanner.merge_dirty()
        print(
            f"done: {len(rows)} shots, {len(scanner.state['errors'])} errors",
            flush=True,
        )
        for e in scanner.state["errors"]:
            print("ERROR:", e, flush=True)
