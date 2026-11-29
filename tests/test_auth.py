from app.settings import settings
from tests.conftest import register_and_login


def test_uses_test_database():
    assert settings.database_url.endswith("/blog_test")


def test_register_ok(client):
    response = client.post("/auth/register", json={
        "email": "mary@test.com", "username": "mary", "password": "secret123"})
    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "mary@test.com"
    


def test_register_same_email_twice(client):

    user = {"email": "mary@test.com","username": "mary", "password": "secret123"}
    client.post("/auth/register", json=user)
    response = client.post("/auth/register", json={**user, "username": "mary2"})
    assert response.status_code == 409


def test_register_short_password(client):
    response = client.post("/auth/register", json={
        "email": "mary@test.com", "username": "mary", "password": "1122"})
    assert response.status_code == 422


def test_login_works(client):
    client.post("/auth/register", json={
        "email": "mary@test.com", "username": "mary", "password": "secret123"})
    response = client.post("/auth/login", data={
        "username": "mary@test.com", "password": "secret123"})
    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    assert response.json()["access_token"]


def test_login_wrong_password(client):
    client.post("/auth/register", json={
        "email": "mary@test.com", "username": "mary", "password": "secret123"})
    response = client.post("/auth/login", data={
        "username": "mary@test.com", "password": "wrongpassword"})
    assert response.status_code == 401


def test_login_unknown_email(client):
    response = client.post("/auth/login", data={
        "username": "nobody@test.com", "password": "secret123"})
    assert response.status_code == 401


def test_me_with_token(client):
    mary_id, headers = register_and_login(client, "mary")
    response = client.get("/auth/me", headers=headers)
    assert response.status_code == 200
    assert response.json()["id"] == mary_id


def test_me_without_token(client):
    response = client.get("/auth/me")
    assert response.status_code == 401