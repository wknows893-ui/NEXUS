from app.core.base import Base
from sqlalchemy.orm import Mapped,mapped_column
from sqlalchemy import ForeignKey,String,DateTime,UniqueConstraint
from datetime import datetime,UTC

class Channel_Membership(Base) :

    __tablename__ = "channel_memberships"
    __table_args__ = (UniqueConstraint("user_id","channel_id"),)

    id : Mapped[int] = mapped_column(
        primary_key=True
    )
    channel_id : Mapped[int] = mapped_column(
        ForeignKey("channels.id"),
        nullable=False
    )
    user_id : Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False
    )
    role : Mapped[str] = mapped_column(
        String(50),
        default="MEMBER"
    )
    joined_at : Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default= lambda : datetime.now(UTC),
    )