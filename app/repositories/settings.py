from ..core.db import session_scope
from ..models import Setting

SETTINGS_ID = 1


def get_settings() -> Setting | None:
    with session_scope() as session:
        return session.get(Setting, SETTINGS_ID)


def update_hours(hours: float) -> None:
    with session_scope() as session:
        row = session.get(Setting, SETTINGS_ID)
        if row is None:
            return
        row.hours = hours
        session.add(row)
        session.commit()


def set_last_run(timestamp: float) -> None:
    with session_scope() as session:
        row = session.get(Setting, SETTINGS_ID)
        if row is None:
            return
        row.last_run = timestamp
        session.add(row)
        session.commit()
