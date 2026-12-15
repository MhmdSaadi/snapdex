import sqlmodel

from app.models import Shot, Topic
from app.repositories import ignored, shots, topics


def test_repositories_use_sqlmodel_select():
    assert shots.select is sqlmodel.select
    assert ignored.select is sqlmodel.select
    assert topics.select is sqlmodel.select

    shot_query = shots.select(Shot)
    topic_query = topics.select(Topic)
    assert type(shot_query).__module__.startswith("sqlmodel")
    assert type(topic_query).__module__.startswith("sqlmodel")
