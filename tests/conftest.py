import os
os.environ["DATABASE_URL"] = "postgresql+psycopg://blog:blog@localhost:5432/blog_test"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text
from app.main import app
from app.database import engine


@pytest.fixture
def client():
    yield TestClient(app)
    with engine.begin() as connection:
        connection.execute(text("TRUNCATE likes, follows, posts, users RESTART IDENTITY CASCADE"))


def register_and_login(client, name):
    email = f"{name}@test.com"
    password = "secret123"

    client.post("/auth/register", json={
        "email": email,
        "username": name,
        "password": password,
    })

    response = client.post("/auth/login", data={
        "username": email,
        "password": password,
    })
    token = response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    me = client.get("/auth/me", headers=headers).json()
    return me["id"], headers