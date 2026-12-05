from tests.conftest import register_and_login


def create_post(client, headers):
    response = client.post("/posts", json={"title": "Hello", "body": "Some text"}, headers=headers)
    assert response.status_code == 201
    return response.json()["id"]


def likes_of(client, post_id):
    return client.get(f"/posts/{post_id}/likes").json()["likes"]


def test_like(client):
    _, mary = register_and_login(client, "mary")
    _, ali = register_and_login(client, "ali")
    post_id = create_post(client, mary)

    assert client.post(f"/posts/{post_id}/like", headers=ali).status_code == 204
    assert likes_of(client, post_id) == 1


def test_like_twice(client):
    _, mary = register_and_login(client, "mary")
    post_id = create_post(client, mary)
    client.post(f"/posts/{post_id}/like", headers=mary)

    assert client.post(f"/posts/{post_id}/like", headers=mary).status_code == 409
    assert likes_of(client, post_id) == 1


def test_count_from_several_users(client):
    _, mary = register_and_login(client, "mary")
    _, ali = register_and_login(client, "ali")
    _, ahmad = register_and_login(client, "ahmad")
    post_id = create_post(client, mary)
    for headers in (mary, ali, ahmad):
        client.post(f"/posts/{post_id}/like", headers=headers)

    assert likes_of(client, post_id) == 3


def test_unlike(client):
    _, mary = register_and_login(client, "mary")
    post_id = create_post(client, mary)
    client.post(f"/posts/{post_id}/like", headers=mary)

    assert client.delete(f"/posts/{post_id}/like", headers=mary).status_code == 204
    assert likes_of(client, post_id) == 0


def test_unlike_when_not_liked(client):
    _, mary = register_and_login(client, "mary")
    post_id = create_post(client, mary)

    assert client.delete(f"/posts/{post_id}/like", headers=mary).status_code == 404


def test_like_unknown_post(client):
    _, mary = register_and_login(client, "mary")

    assert client.post("/posts/999999/like", headers=mary).status_code == 404
    assert client.get("/posts/999999/likes").status_code == 404


def test_like_without_token(client):
    _, mary = register_and_login(client, "mary")
    post_id = create_post(client, mary)

    assert client.post(f"/posts/{post_id}/like").status_code == 401
    assert client.delete(f"/posts/{post_id}/like").status_code == 401


def test_delete_post_with_likes(client):
    _, mary = register_and_login(client, "mary")
    _, ali = register_and_login(client, "ali")
    post_id = create_post(client, mary)
    client.post(f"/posts/{post_id}/like", headers=ali)

    assert client.delete(f"/posts/{post_id}", headers=mary).status_code == 204
    assert client.get(f"/posts/{post_id}/likes").status_code == 404
