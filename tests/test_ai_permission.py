from tests.conftest import register_and_login


def create_post(client, headers):
    response = client.post("/posts", json={"title": "Hello", "body": "Some text"}, headers=headers)
    assert response.status_code == 201
    return response.json()


def set_permission(client, post_id, headers, allowed):
    return client.put(f"/posts/{post_id}/ai-permission", json={"allowed": allowed}, headers=headers)


def test_new_post_is_not_allowed_by_default(client):
    _, mary = register_and_login(client, "mary")
    post = create_post(client, mary)

    assert post["ai_allowed"] is False


def test_author_grants_permission(client):
    _, mary = register_and_login(client, "mary")
    post_id = create_post(client, mary)["id"]

    response = set_permission(client, post_id, mary, True)
    assert response.status_code == 200
    assert response.json()["ai_allowed"] is True
    assert client.get(f"/posts/{post_id}").json()["ai_allowed"] is True


def test_author_revokes_permission(client):
    _, mary = register_and_login(client, "mary")
    post_id = create_post(client, mary)["id"]
    set_permission(client, post_id, mary, True)

    response = set_permission(client, post_id, mary, False)
    assert response.status_code == 200
    assert client.get(f"/posts/{post_id}").json()["ai_allowed"] is False


def test_granting_twice_is_fine(client):
    _, mary = register_and_login(client, "mary")
    post_id = create_post(client, mary)["id"]
    set_permission(client, post_id, mary, True)

    response = set_permission(client, post_id, mary, True)
    assert response.status_code == 200
    assert response.json()["ai_allowed"] is True


def test_only_the_author_decides(client):
    _, mary = register_and_login(client, "mary")
    _, ali = register_and_login(client, "ali")
    post_id = create_post(client, mary)["id"]

    assert set_permission(client, post_id, ali, True).status_code == 403
    assert client.get(f"/posts/{post_id}").json()["ai_allowed"] is False


def test_unknown_post(client):
    _, mary = register_and_login(client, "mary")

    assert set_permission(client, 999999, mary, True).status_code == 404


def test_without_token(client):
    _, mary = register_and_login(client, "mary")
    post_id = create_post(client, mary)["id"]

    assert client.put(f"/posts/{post_id}/ai-permission", json={"allowed": True}).status_code == 401


def test_invalid_body(client):
    _, mary = register_and_login(client, "mary")
    post_id = create_post(client, mary)["id"]

    assert client.put(f"/posts/{post_id}/ai-permission", json={}, headers=mary).status_code == 422
    assert client.put(f"/posts/{post_id}/ai-permission", json={"allowed": "maybe"}, headers=mary).status_code == 422
    assert client.put(f"/posts/{post_id}/ai-permission",
                      json={"allowed": True, "author_id": 2}, headers=mary).status_code == 422


def test_editing_a_post_keeps_the_permission(client):
    _, mary = register_and_login(client, "mary")
    post_id = create_post(client, mary)["id"]
    set_permission(client, post_id, mary, True)

    client.patch(f"/posts/{post_id}", json={"title": "New title"}, headers=mary)
    assert client.get(f"/posts/{post_id}").json()["ai_allowed"] is True
