from app.core.base import Base
from sqlalchemy.orm import Mapped,mapped_column
from sqlalchemy import ForeignKey,String,DateTime
from datetime import datetime,UTC

class Channel(Base) :

    __tablename__ = "channels"

    id : Mapped[int] = mapped_column(
        primary_key=True
    )
    organization_id : Mapped[int] = mapped_column(
        ForeignKey("organizations.id"),
        nullable=False
    )
    name : Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )
    description : Mapped[str] = mapped_column(
        String(500),
        nullable=False
    )
    created_by : Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False
    )
    is_private : Mapped[bool] = mapped_column(
        nullable=False
    )
    created_at : Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default= lambda : datetime.now(UTC),
    )