from app.contracts.follow_repository import FollowRepository
from app.contracts.user_repository import UserRepository
from app.schemas.user import UserRead



class UserNotFoundError(Exception):
    def __init__(self, user_id: int):
        self.user_id = user_id
        self.detail =f"User with ID: {user_id} doesn't exist."

class SelfFollowError(Exception):
    detail= "a user cann't follow him/herself"

class SelfUnfollowError(Exception):
    detail= "a user cann't unfollow him/herself"
class FollowAlreadyExistsError(Exception):
    def __init__(self, user_id: int):
        self.user_id = user_id
        self.detail = f"you already follow id: {user_id}"

class NotFollowingError(Exception):
    def __init__(self, user_id: int):
        self.user_id = user_id
        self.detail = f"you do not follow id: {user_id}"

class FollowUseCases:

    def __init__(self, repo: FollowRepository, user_repo: UserRepository):
        self.repo = repo
        self.user_repo = user_repo


    def follow(self, follower_id: int, followed_id: int):
        if follower_id == followed_id:
            raise SelfFollowError
        if self.repo.exists(follower_id, followed_id):
            raise FollowAlreadyExistsError(followed_id)
        elif self.user_repo.exists_by_id(followed_id):
            if not self.repo.follow(follower_id, followed_id): #race condition, user is using two device
                raise FollowAlreadyExistsError(followed_id)
        else:
            raise UserNotFoundError(followed_id)    #the same user double clicked to follow

    def list_following(self, user_id:int, limit: int, offset: int) -> list[UserRead]:
        return self.repo.get_following(user_id=user_id, limit=limit, offset=offset)


    def unfollow(self, follower_id: int, followed_id: int):
        if follower_id == followed_id:
            raise SelfUnfollowError
       
        if not self.repo.unfollow(follower_id, followed_id):
            raise NotFollowingError(followed_id)