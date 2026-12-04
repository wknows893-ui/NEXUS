from app.core.base import Base
from sqlalchemy.orm import Mapped,mapped_column
from sqlalchemy import ForeignKey,String,DateTime,JSON
from datetime import datetime,UTC
from typing import Any

class Activity(Base) :

    __tablename__ = "activities"

    id : Mapped[int] = mapped_column(
        primary_key=True
    )
    organization_id : Mapped[int] = mapped_column(
        ForeignKey("organizations.id"),
        nullable=False
    )
    actor_id : Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False
    )
    entity_type : Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )
    entity_id : Mapped[int] = mapped_column(nullable=False)
    action : Mapped[str] = mapped_column(
        String(200),
        nullable=False
    )
    metadata_ : Mapped[dict[str|Any]|None] = mapped_column(
        "metadata",
        JSON,
        default = dict,
        nullable=True
    )
    created_at : Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default= lambda : datetime.now(UTC)
    )