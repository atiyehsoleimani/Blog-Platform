from sqlalchemy import select, delete
from sqlalchemy.orm import Session
from app.contracts.follow_repository import FollowRepository
from app.models.follow import Follow
from app.models.user import User
from sqlalchemy.exc import IntegrityError 
from app.schemas.user import UserRead


class SqlAlchemyFollowRepository(FollowRepository):

    def __init__(self, session: Session):
        self.session = session

    def exists(self, follower_id, followed_id) -> bool:
        follow = self.session.get(Follow, {"follower_id": follower_id, "followed_id": followed_id}) 
        return follow is not None
       

    def follow(self, follower_id: int, followed_id: int) -> bool:
        try:
            self.session.add(Follow(follower_id=follower_id, followed_id=followed_id))
            self.session.commit()
            return True
        except IntegrityError:
            self.session.rollback()
        return False

    def get_following(self, user_id: int, limit: int, offset: int) -> list[UserRead]:
        statement = (
            select(User)
            .join(Follow, Follow.followed_id == User.id)
            .where(Follow.follower_id == user_id)
            .order_by(Follow.created_at.desc(), User.id.desc())
            .limit(limit)
            .offset(offset)
        )
        users = self.session.scalars(statement).all()
        user_list: list[UserRead] = []
        for user in users:
            user_list.append(UserRead.model_validate(user))
        return user_list

    def unfollow(self, follower_id, followed_id) -> bool:
        
        result = self.session.execute( delete(Follow).where(Follow.followed_id == followed_id , 
                                Follow.follower_id == follower_id))
        self.session.commit()
        return result.rowcount > 0
        
        
      
            
            

        