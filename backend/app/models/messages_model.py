from app.core.base import Base
from sqlalchemy.orm import Mapped,mapped_column
from sqlalchemy import ForeignKey,String,DateTime
from datetime import datetime,UTC

class Message(Base) :

    __tablename__ = "messages"

    id : Mapped[int] = mapped_column(
        primary_key=True
    )
    channel_id : Mapped[int] = mapped_column(
            ForeignKey("channels.id"),
            nullable=False
    )
    sender_id : Mapped[int] = mapped_column(
            ForeignKey("users.id"),
            nullable=False
    )
    content : Mapped[str] = mapped_column(
        String(500),
        nullable=False
    )
    created_at : Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default= lambda : datetime.now(UTC),
    )
    updated_at : Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default= lambda : datetime.now(UTC),
        onupdate=lambda : datetime.now(UTC)
    )
    deleted_at : Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        default= None
    )