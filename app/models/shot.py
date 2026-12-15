from datetime import datetime

from sqlalchemy import DateTime, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlmodel import Field, SQLModel


class Shot(SQLModel, table=True):
    __tablename__ = "shots"

    hash: str = Field(primary_key=True)
    path: str
    topic_id: int | None = Field(default=None, foreign_key="topics.id")
    data: dict | None = Field(default=None, sa_type=JSONB)
    created: datetime | None = Field(
        default=None,
        sa_type=DateTime(timezone=True),
        sa_column_kwargs={"server_default": func.now()},
    )
