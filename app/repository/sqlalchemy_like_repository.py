from sqlalchemy import delete, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.contracts.like_repository import LikeRepository
from app.models.like import Like


class SqlAlchemyLikeRepository(LikeRepository):

    def __init__(self, session: Session):
        self.session = session

    def like(self, user_id: int, post_id: int) -> bool:
        try:
            self.session.add(Like(user_id=user_id, post_id=post_id))
            self.session.commit()
            return True
        except IntegrityError:
            # the composite primary key refused a second like (also on a double click)
            self.session.rollback()
            return False

    def unlike(self, user_id: int, post_id: int) -> bool:
        result = self.session.execute(
            delete(Like).where(Like.user_id == user_id, Like.post_id == post_id)
        )
        self.session.commit()
        return result.rowcount > 0

    def count(self, post_id: int) -> int:
        return self.session.scalar(
            select(func.count()).select_from(Like).where(Like.post_id == post_id)
        )
