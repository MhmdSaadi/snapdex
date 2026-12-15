from sqlalchemy import delete, exists, func, update
from sqlmodel import select

from ..core.db import session_scope
from ..models import IgnoredShot, Shot, Topic

_SUMMARY_FIELDS = {"medium": "summary_medium", "normal": "summary"}


def list_topics() -> list[Topic]:
    with session_scope() as session:
        return list(session.exec(select(Topic).order_by(Topic.id)).all())


def list_topics_ordered_by_name() -> list[Topic]:
    with session_scope() as session:
        return list(
            session.exec(select(Topic).order_by(Topic.category, Topic.topic)).all()
        )


def get_topic(topic_id: int) -> Topic | None:
    with session_scope() as session:
        return session.get(Topic, topic_id)


def create_topic(category: str, topic: str) -> Topic:
    with session_scope() as session:
        row = session.exec(
            select(Topic).where(Topic.category == category, Topic.topic == topic)
        ).first()
        if row is None:
            row = Topic(category=category, topic=topic)
        else:
            row.dirty = True
        session.add(row)
        session.commit()
        session.refresh(row)
        return row


def mark_dirty(topic_id: int) -> None:
    with session_scope() as session:
        session.execute(update(Topic).where(Topic.id == topic_id).values(dirty=True))
        session.commit()


def mark_all_dirty() -> None:
    with session_scope() as session:
        session.execute(update(Topic).values(dirty=True))
        session.commit()


def set_topic_data(topic_id: int, data: dict) -> None:
    with session_scope() as session:
        row = session.get(Topic, topic_id)
        if row is None:
            return
        row.data = data
        row.dirty = False
        session.add(row)
        session.commit()


def set_topic_summary(topic_id: int, level: str, summary: str) -> bool:
    field = _SUMMARY_FIELDS.get(level)
    if not field:
        raise ValueError(f"Unknown summary level: {level}")
    with session_scope() as session:
        row = session.get(Topic, topic_id)
        if row is None or row.dirty is not False:
            return False
        data = dict(row.data or {})
        data[field] = summary
        result = session.execute(
            update(Topic)
            .where(Topic.id == topic_id, Topic.dirty.is_(False))
            .values(data=data)
        )
        session.commit()
        return result.rowcount > 0


def delete_topic(topic_id: int) -> None:
    with session_scope() as session:
        row = session.get(Topic, topic_id)
        if row is not None:
            session.delete(row)
            session.commit()


def delete_topic_records(
    topic_id: int, ignored_shots: list[tuple[str, str | None]] | None = None
) -> None:
    with session_scope() as session:
        for shot_hash, path in ignored_shots or []:
            if session.get(IgnoredShot, shot_hash) is None:
                session.add(IgnoredShot(hash=shot_hash, path=path))
        session.execute(delete(Shot).where(Shot.topic_id == topic_id))
        row = session.get(Topic, topic_id)
        if row is not None:
            session.delete(row)
        session.commit()


def archive_topic_images(
    topic_id: int, ignored_shots: list[tuple[str, str | None]]
) -> bool:
    with session_scope() as session:
        row = session.get(Topic, topic_id)
        if row is None:
            return False
        for shot_hash, path in ignored_shots:
            if session.get(IgnoredShot, shot_hash) is None:
                session.add(IgnoredShot(hash=shot_hash, path=path))
        data = dict(row.data or {})
        data["images_deleted"] = True
        session.execute(update(Topic).where(Topic.id == topic_id).values(data=data))
        session.execute(delete(Shot).where(Shot.topic_id == topic_id))
        session.commit()
        return True


def list_dirty_topics() -> list[Topic]:
    with session_scope() as session:
        return list(
            session.exec(
                select(Topic).where(Topic.dirty.is_(True)).order_by(Topic.id)
            ).all()
        )


def delete_orphan_topics() -> None:
    shot_exists = exists(select(Shot.hash).where(Shot.topic_id == Topic.id))
    archived = func.coalesce(Topic.data["images_deleted"].astext, "false") == "true"
    with session_scope() as session:
        session.execute(delete(Topic).where(~shot_exists, ~archived))
        session.commit()
