from abc import ABC, abstractmethod


class LikeRepository(ABC):

    @abstractmethod
    def like(self, user_id: int, post_id: int) -> bool:
        """Save the like. False if this user already likes this post."""
        raise NotImplementedError

    @abstractmethod
    def unlike(self, user_id: int, post_id: int) -> bool:
        """Remove the like. False if there was nothing to remove."""
        raise NotImplementedError

    @abstractmethod
    def count(self, post_id: int) -> int:
        raise NotImplementedError
