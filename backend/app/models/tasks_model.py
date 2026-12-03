from app.core.base import Base
from sqlalchemy.orm import mapped_column,Mapped
from sqlalchemy import ForeignKey,String,DateTime
from datetime import datetime,UTC
class Task(Base) :

    __tablename__ = "tasks"

    id : Mapped[int] = mapped_column(
        primary_key=True
    )
    project_id : Mapped[int] = mapped_column(
        ForeignKey("projects.id"),
        nullable=False
    )
    title : Mapped[str] = mapped_column(
        String(80),
        nullable=False
    )
    description : Mapped[str] = mapped_column(
        String(500),
        nullable=False
    )
    status : Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="TODO"
    )
    priority : Mapped[str] = mapped_column(
        String,
        nullable=False,
        default="MEDIUM"
    )
    assignee_id : Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=True
    )
    creator_id : Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False
    )
    due_date : Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )
    created_at : Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default = lambda : datetime.now(UTC)
    )
    updated_at : Mapped[datetime] = mapped_column(
        DateTime(timezone = True),
        default = lambda : datetime.now(UTC),
        onupdate= lambda : datetime.now(UTC)
    )
    completed_at : Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )
