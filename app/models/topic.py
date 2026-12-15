from sqlalchemy import UniqueConstraint, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlmodel import Field, SQLModel


class Topic(SQLModel, table=True):
    __tablename__ = "topics"
    __table_args__ = (UniqueConstraint("category", "topic"),)

    id: int | None = Field(default=None, primary_key=True)
    category: str
    topic: str
    data: dict | None = Field(default=None, sa_type=JSONB)
    dirty: bool = Field(
        default=True,
        nullable=True,
        sa_column_kwargs={"server_default": text("true")},
    )
