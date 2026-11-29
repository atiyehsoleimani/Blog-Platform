from tests.conftest import register_and_login


def create_post(client, headers, title="Hello world", body="body text"):
    response = client.post("/posts", json={"title": title, "body": body}, headers=headers)
    assert response.status_code == 201
    return response.json()

def test_create_post(client):

    mary_id, mary_token = register_and_login(client, "mary")
    response = client.post("/posts", json={"title": "Hi", "body": "Text"}, headers=mary_token)

    assert response.status_code == 201
    assert response.json()["author_id"] == mary_id


def test_create_post_without_token(client):
    response = client.post("/posts", json={"title": "Hi", "body": "Text"})
    assert response.status_code == 401


def test_create_post_empty_title(client):

    _, mary_token = register_and_login(client, "mary")
    response = client.post("/posts", json={"title": "", "body": "Text"}, headers=mary_token)
    assert response.status_code == 422

def test_get_post(client):

    _, mary_token = register_and_login(client, "mary")
    post = create_post(client, mary_token, title="My title")
    response = client.get(f"/posts/{post['id']}")
    assert response.status_code == 200
    assert response.json()["title"] == "My title"


def test_get_unknown_post(client):
    response = client.get("/posts/999")
    assert response.status_code == 404


def test_edit_only_title(client):

    _, mary_token = register_and_login(client, "mary")
    post = create_post(client, mary_token, title="Old title", body="Old body")
    response = client.patch(f"/posts/{post['id']}", json={"title": "New title"}, headers=mary_token)

    assert response.status_code == 200
    assert response.json()["title"] == "New title"
    assert response.json()["body"] == "Old body"


def test_edit_empty_body(client):
    _, mary_token = register_and_login(client, "mary")
    post = create_post(client, mary_token)
    response = client.patch(f"/posts/{post['id']}", json={"body": ""}, headers=mary_token)
    assert response.status_code == 422
    


def test_edit_someone_elses_post(client):

    _, mary_token = register_and_login(client, "mary")
    _, ali = register_and_login(client, "ali")
    post = create_post(client, mary_token)
    response = client.patch(f"/posts/{post['id']}", json={"title": "Hacked"}, headers=ali)
    assert response.status_code == 403