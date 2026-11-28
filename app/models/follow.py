from app.database import Base
from sqlalchemy import ForeignKey, CheckConstraint, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime, timezone


class Follow(Base):

    __tablename__="follows"
    __table_args__ = (
        CheckConstraint("follower_id != followed_id", name="no_self_follow"),
    )

    follower_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    followed_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True),default=lambda: datetime.now(timezone.utc))