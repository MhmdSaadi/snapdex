from sqlalchemy import select

from ..core.db import session_scope
from ..models import Shot


def list_shots() -> list[Shot]:
    with session_scope() as session:
        return list(session.exec(select(Shot).order_by(Shot.created, Shot.hash)).all())


def list_known_shots() -> list[Shot]:
    with session_scope() as session:
        return list(session.exec(select(Shot)).all())


def get_shot_path(shot_hash: str) -> str | None:
    with session_scope() as session:
        row = session.get(Shot, shot_hash)
        return row.path if row is not None else None


def list_shots_for_topic(topic_id: int) -> list[Shot]:
    with session_scope() as session:
        return list(
            session.exec(
                select(Shot)
                .where(Shot.topic_id == topic_id)
                .order_by(Shot.created, Shot.hash)
            ).all()
        )


def upsert_shot(
    shot_hash: str, path: str, topic_id: int | None, data: dict | None
) -> None:
    with session_scope() as session:
        row = session.get(Shot, shot_hash)
        if row is None:
            row = Shot(hash=shot_hash, path=path, topic_id=topic_id, data=data)
        else:
            row.path = path
            row.topic_id = topic_id
            row.data = data
        session.add(row)
        session.commit()


def update_shot(
    shot_hash: str, path: str, topic_id: int | None, data: dict | None
) -> None:
    with session_scope() as session:
        row = session.get(Shot, shot_hash)
        if row is None:
            return
        row.path = path
        row.topic_id = topic_id
        row.data = data
        session.add(row)
        session.commit()


def update_shot_path(shot_hash: str, path: str) -> None:
    with session_scope() as session:
        row = session.get(Shot, shot_hash)
        if row is None:
            return
        row.path = path
        session.add(row)
        session.commit()


def update_shot_topic_path(shot_hash: str, topic_id: int, path: str) -> None:
    with session_scope() as session:
        row = session.get(Shot, shot_hash)
        if row is None:
            return
        row.topic_id = topic_id
        row.path = path
        session.add(row)
        session.commit()


def delete_shot(shot_hash: str) -> None:
    with session_scope() as session:
        row = session.get(Shot, shot_hash)
        if row is not None:
            session.delete(row)
            session.commit()
