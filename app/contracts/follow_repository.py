from abc import ABC, abstractmethod
from app.schemas.user import UserRead



class FollowRepository(ABC):

    @abstractmethod
    def exists(self, follower_id: int, followed_id: int) -> bool:
        raise NotImplementedError

    @abstractmethod
    def follow(self, follower_id: int, followed_id: int) -> bool:
        raise NotImplementedError

    @abstractmethod
    def get_following(self, user_id: int, limit: int, offset: int) -> list[UserRead]:
        raise NotImplementedError

    @abstractmethod
    def unfollow(self, follower_id: int, followed_id: int) -> bool:
        raise NotImplementedError
    