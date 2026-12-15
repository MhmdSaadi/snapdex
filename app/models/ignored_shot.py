from datetime import datetime

from sqlalchemy import DateTime, func
from sqlmodel import Field, SQLModel


class IgnoredShot(SQLModel, table=True):
    __tablename__ = "ignored_shots"

    hash: str = Field(primary_key=True)
    path: str | None = Field(default=None)
    created: datetime | None = Field(
        default=None,
        sa_type=DateTime(timezone=True),
        sa_column_kwargs={"server_default": func.now()},
    )
