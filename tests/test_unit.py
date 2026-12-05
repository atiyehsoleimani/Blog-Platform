from unittest.mock import Mock

import jwt
import pytest

from app import security
from app.use_cases.post_use_cases import PostUseCases, PostPermissionError
from app.use_cases.follow_use_cases import FollowUseCases, FollowAlreadyExistsError


def test_password_is_hashed_and_can_be_verified():
    hashed = security.hash_password("secret123")

    assert hashed != "secret123"
    assert security.verify_password("secret123", hashed) is True
    assert security.verify_password("wrong-password", hashed) is False


def test_token_gives_back_the_user_id():
    token = security.create_access_token(42)

    assert security.decode_access_token(token, security.ALGORITHM) == 42


def test_token_with_wrong_secret_is_refused():
    fake_token = jwt.encode({"sub": "42"}, "not-the-real-secret", algorithm="HS256")

    assert security.decode_access_token(fake_token, security.ALGORITHM) is None


def test_only_author_can_delete_post():
    post_repo = Mock()
    post_repo.get_by_id.return_value = Mock(author_id=1)
    
    use_cases = PostUseCases(repo=post_repo, user_repo=Mock(), indexer=Mock())

    with pytest.raises(PostPermissionError):
        use_cases.delete(post_id=7, current_user_id=2)

    post_repo.delete.assert_not_called()


