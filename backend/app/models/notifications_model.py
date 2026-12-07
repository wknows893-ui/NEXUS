from app.core.base import Base
from sqlalchemy.orm import Mapped,mapped_column
from sqlalchemy import ForeignKey,String,DateTime,Boolean
from datetime import datetime,UTC

class Notification(Base) :

    __tablename__ = "notifications"

    id : Mapped[int] = mapped_column(
        primary_key=True
    )
    user_id : Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False
    )
    type_ : Mapped[str] = mapped_column(
            String(100),
            nullable=False
    )
    title : Mapped[str] = mapped_column(
            String(100),
            nullable=False
    )
    message : Mapped[str] = mapped_column(
            String(100),
            nullable=False
    )
    entity_type : Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )
    entity_id : Mapped[int] = mapped_column(nullable=False)
    is_read : Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False
    )
    created_at : Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default= lambda : datetime.now(UTC)
    )