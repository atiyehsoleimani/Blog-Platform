from fastapi import Depends, APIRouter, HTTPException
from app.use_cases.user_use_cases import UserUseCases
from app.dependencies import get_current_user,get_follow_use_cases
from app.schemas.user import UserRead
from app.use_cases.follow_use_cases import FollowUseCases, UserNotFoundError, SelfFollowError,FollowAlreadyExistsError

router = APIRouter()

@router.post("/users/{user_id}/follow", status_code=204)
def create_follow(user_id: int, user: UserRead=Depends(get_current_user), follow_use_cases: FollowUseCases=Depends(get_follow_use_cases)):
    follower_id = user.id
    followed_id = user_id
    try:
        follow_use_cases.follow(follower_id, followed_id)
    except UserNotFoundError as e:
        raise HTTPException(status_code=404, detail=e.detail)
    except SelfFollowError as e:
        raise HTTPException(status_code=400, detail=e.detail)
    except FollowAlreadyExistsError as e: 
        raise HTTPException(status_code=409, detail=e.detail) #confilict


    

