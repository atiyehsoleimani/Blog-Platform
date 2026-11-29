from tests.conftest import register_and_login

def test_follow_ok(client):

    _, ahmad_token = register_and_login(client=client, name="Ahmad")
    mary_id,_ = register_and_login(client=client, name="Mary")
    response = client.post(f"/users/{mary_id}/follow", headers=ahmad_token)
    assert response.status_code == 204

def test_follow_self_follow(client):

    ahmad_id, ahmad_token = register_and_login(client=client, name="Ahmad")
    response = client.post(f"/users/{ahmad_id}/follow", headers=ahmad_token)
    assert response.status_code == 400

def test_follow_not_existed_user(client):

    _, ahmad_token = register_and_login(client=client, name="Ahmad")
    response = client.post(f"/users/999/follow", headers=ahmad_token)
    assert response.status_code == 404

def test_follow_already_existed(client):

    _, ahmad_token = register_and_login(client=client, name="Ahmad")
    mary_id,_ = register_and_login(client=client, name="Mary")
    client.post(f"/users/{mary_id}/follow", headers=ahmad_token)
    response = client.post(f"/users/{mary_id}/follow", headers=ahmad_token)
    assert response.status_code == 409

def test_my_following(client):
    _, mary = register_and_login(client, "mary")
    ali_id, _ = register_and_login(client, "ali")
    client.post(f"/users/{ali_id}/follow", headers=mary)

    response = client.get("/me/following", headers=mary)
    assert response.status_code == 200
    users = response.json()
    assert len(users) == 1
    assert users[0]["id"] == ali_id


def test_my_following_without_token(client):
    
    assert client.get("/me/following").status_code == 401


# unfollow -----------------------------------

def test_unfollow(client):
    _, mary = register_and_login(client, "mary")
    ali_id, _ = register_and_login(client, "ali")
    client.post(f"/users/{ali_id}/follow", headers=mary)

    response = client.delete(f"/users/{ali_id}/follow", headers=mary)
    assert response.status_code == 204
    assert client.get("/me/following", headers=mary).json() == []



def test_unfollow_when_not_following(client):
    _, mary = register_and_login(client, "mary")
    ali_id, _ = register_and_login(client, "ali")

    response = client.delete(f"/users/{ali_id}/follow", headers=mary)
    assert response.status_code == 404


def test_unfollow_yourself(client):
    mary_id, mary = register_and_login(client, "mary")

    response = client.delete(f"/users/{mary_id}/follow", headers=mary)
    assert response.status_code == 400


def test_unfollow_unknown_user(client):
    _, mary = register_and_login(client, "mary")

    response = client.delete("/users/999999/follow", headers=mary)
    assert response.status_code == 404


def test_unfollow_without_token(client):
    ali_id, _ = register_and_login(client, "ali")

    response = client.delete(f"/users/{ali_id}/follow")
    assert response.status_code == 401









