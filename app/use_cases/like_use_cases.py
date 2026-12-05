from app.contracts.like_repository import LikeRepository
from app.contracts.post_repository import PostRepository
from app.schemas.like import LikeCount
from app.use_cases.post_use_cases import PostNotFoundError


class AlreadyLikedError(Exception):
    def __init__(self, post_id: int):
        self.post_id = post_id
        self.detail = f"You already like post {post_id}."


class NotLikedError(Exception):
    def __init__(self, post_id: int):
        self.post_id = post_id
        self.detail = f"You do not like post {post_id}."


class LikeUseCases:

    def __init__(self, like_repo: LikeRepository, post_repo: PostRepository):
        self.like_repo = like_repo
        self.post_repo = post_repo

    def _check_post_exists(self, post_id: int) -> None:
        if self.post_repo.get_by_id(post_id) is None:
            raise PostNotFoundError

    def like(self, user_id: int, post_id: int) -> None:
        self._check_post_exists(post_id)
        if not self.like_repo.like(user_id, post_id):
            raise AlreadyLikedError(post_id)

    def unlike(self, user_id: int, post_id: int) -> None:
        self._check_post_exists(post_id)
        if not self.like_repo.unlike(user_id, post_id):
            raise NotLikedError(post_id)

    def count(self, post_id: int) -> LikeCount:
        self._check_post_exists(post_id)
        return LikeCount(post_id=post_id, likes=self.like_repo.count(post_id))
