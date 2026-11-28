from sqlalchemy import select
from sqlalchemy.orm import Session
from app.contracts.follow_repository import FollowRepository
from app.models.follow import Follow
from sqlalchemy.exc import IntegrityError 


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
      
            
            

        