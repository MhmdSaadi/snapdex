from sqlalchemy import select

from ..core.db import session_scope
from ..models import IgnoredShot


def list_ignored_hashes():
    with session_scope() as session:
        return set(session.exec(select(IgnoredShot.hash)).all())
