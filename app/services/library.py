from collections import defaultdict
from datetime import datetime, timezone

from ..repositories import settings as settings_repo
from ..repositories import shots as shot_repo
from ..repositories import topics as topic_repo
from . import scanner


def overview() -> dict:
    topics = topic_repo.list_topics_ordered_by_name()
    shot_rows = shot_repo.list_shots()
    shots_by_topic: dict[int | None, list[dict]] = defaultdict(list)
    for shot in shot_rows:
        data = shot.data or {}
        shots_by_topic[shot.topic_id].append(
            {
                "hash": shot.hash,
                "title": data.get("title") or "Screenshot",
                "purpose": data.get("purpose") or "",
                "benefit": data.get("benefit") or "",
            }
        )
    counts: dict[str, int] = defaultdict(int)
    rows = []
    for t in topics:
        counts[t.category] += 1
        data = t.data or {}
        rows.append(
            {
                "id": t.id,
                "category": t.category,
                "topic": t.topic,
                "summary": data.get("summary"),
                "summaryShort": data.get("summary_short"),
                "summaryMedium": data.get("summary_medium"),
                "benefits": data.get("benefits") or [],
                "items": data.get("items") or [],
                "shots": shots_by_topic[t.id],
                "imagesDeleted": bool(data.get("images_deleted")),
            }
        )
    s = settings_repo.get_settings()
    if s is None:
        raise RuntimeError("Settings row is missing; run database init first")
    last_run = (
        datetime.fromtimestamp(s.last_run, timezone.utc).isoformat()
        if s.last_run
        else None
    )
    return {
        "topics": rows,
        "categories": [
            {"name": name, "count": count} for name, count in sorted(counts.items())
        ],
        "stats": {
            "topics": len(rows),
            "shots": len(shot_rows),
            "categories": len(counts),
        },
        "hours": s.hours,
        "lastRun": last_run,
        "scanning": scanner.lock.locked(),
        "errors": list(scanner.state["errors"]),
    }
