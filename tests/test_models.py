from sqlmodel import SQLModel

from app import models  # noqa: F401


def test_expected_tables_registered():
    assert {"topics", "shots", "settings", "ignored_shots", "ai_settings"} <= set(
        SQLModel.metadata.tables
    )


def test_table_columns():
    topics = SQLModel.metadata.tables["topics"]
    shots = SQLModel.metadata.tables["shots"]
    settings = SQLModel.metadata.tables["settings"]

    assert {"id", "category", "topic", "data", "dirty"} <= set(topics.columns.keys())
    assert {"hash", "path", "topic_id", "data", "created"} <= set(shots.columns.keys())
    assert {"id", "hours", "last_run"} <= set(settings.columns.keys())
