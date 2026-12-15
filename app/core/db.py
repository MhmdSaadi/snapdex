from contextlib import contextmanager

from sqlalchemy import create_engine, text
from sqlmodel import Session, SQLModel

from .. import models
from . import config

_engine = None


def _database_url():
    url = config.database_url()
    if url.startswith("postgresql://"):
        return "postgresql+psycopg://" + url[len("postgresql://") :]
    if url.startswith("postgres://"):
        return "postgresql+psycopg://" + url[len("postgres://") :]
    return url


def get_engine():
    global _engine
    if _engine is None:
        _engine = create_engine(_database_url(), pool_pre_ping=True)
    return _engine


@contextmanager
def session_scope():
    with Session(get_engine()) as session:
        yield session


def init():
    SQLModel.metadata.create_all(get_engine())
    with session_scope() as session:
        if session.get(models.Setting, 1) is None:
            session.add(models.Setting(id=1, hours=config.scan_hours(), last_run=0))
            session.commit()


def ping():
    with session_scope() as session:
        session.execute(text("SELECT 1"))
