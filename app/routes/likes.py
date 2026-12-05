from fastapi import APIRouter, Depends, HTTPException

from app.dependencies import get_current_user, get_like_use_cases
from app.schemas.like import LikeCount
from app.schemas.user import UserRead
from app.use_cases.like_use_cases import AlreadyLikedError, LikeUseCases, NotLikedError
from app.use_cases.post_use_cases import PostNotFoundError

router = APIRouter()


@router.post("/posts/{post_id}/like", status_code=204)
def like_post(post_id: int, user: UserRead = Depends(get_current_user),
              like_use_cases: LikeUseCases = Depends(get_like_use_cases)):
    try:
        like_use_cases.like(user_id=user.id, post_id=post_id)
    except PostNotFoundError as e:
        raise HTTPException(status_code=404, detail=e.detail)
    except AlreadyLikedError as e:
        raise HTTPException(status_code=409, detail=e.detail)


@router.delete("/posts/{post_id}/like", status_code=204)
def unlike_post(post_id: int, user: UserRead = Depends(get_current_user),
                like_use_cases: LikeUseCases = Depends(get_like_use_cases)):
    try:
        like_use_cases.unlike(user_id=user.id, post_id=post_id)
    except PostNotFoundError as e:
        raise HTTPException(status_code=404, detail=e.detail)
    except NotLikedError as e:
        raise HTTPException(status_code=404, detail=e.detail)


@router.get("/posts/{post_id}/likes")
def count_likes(post_id: int, like_use_cases: LikeUseCases = Depends(get_like_use_cases)) -> LikeCount:
    try:
        return like_use_cases.count(post_id)
    except PostNotFoundError as e:
        raise HTTPException(status_code=404, detail=e.detail)
