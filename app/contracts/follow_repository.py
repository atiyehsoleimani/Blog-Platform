from abc import ABC, abstractmethod



class FollowRepository(ABC):

    @abstractmethod
    def exists(self, follower_id: int, followed_id: int) -> bool:
        raise NotImplementedError

    @abstractmethod
    def follow(self, follower_id: int, followed_id: int):
        raise NotImplementedError
    