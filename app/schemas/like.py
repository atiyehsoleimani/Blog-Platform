from pydantic import BaseModel


class LikeCount(BaseModel):
    post_id: int
    likes: int
