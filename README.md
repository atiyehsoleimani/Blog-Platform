# Blog Platform API

This is my final project for the ReDI Back-end Development course (Autumn 2026).

It is a backend for a small blog. Users can register and log in, write posts,
edit and delete their own posts, read other people's posts, and follow/unfollow other users.
You can try everything in Swagger (`/docs`), with the demo UI (`ui/index.html`),
with the Postman/Bruno collection, or with the tests.

## Features

- **Register and log in** with email and password. Passwords are never saved as plain
  text, only as an Argon2 hash.
- **JWT login**: after login you get a token. You send it in the `Authorization` header
  for everything that needs a login.
- **Posts (CRUD)**: create, read, update (only the fields you send) and delete posts.
- **Only the author** can edit or delete a post. Other users get `403`.
- **Pagination** for the list of posts of a user (`limit` and `offset`).
- **Follow / unfollow** other users, and see the list of people you follow.
- **Swagger documentation** at `/docs`, made automatically by FastAPI.
- **Unit and integration tests** with pytest, using a separate test database.

## Tech stack

| What | Tool |
|---|---|
| Language | Python 3.12 |
| Web framework | FastAPI |
| Database | PostgreSQL 16 |
| ORM | SQLAlchemy 2 |
| Migrations | Alembic |
| Validation | Pydantic |
| Passwords | pwdlib (Argon2) |
| Tokens | PyJWT |
| Tests | pytest + FastAPI TestClient |
| Package manager | uv |

## Why PostgreSQL?

My data has clear relations: a post belongs to a user, and a follow connects two users.
A relational database fits this very well. With PostgreSQL the database itself protects
the data, even if my code has a bug:

- **Foreign keys**: a post cannot point to a user that does not exist.
- **`ON DELETE RESTRICT`**: a user who still has posts cannot be deleted by accident.
- **Composite primary key** on `follows (follower_id, followed_id)`: you cannot follow
  the same person twice, even if two requests come at the same time (double click).
- **`CHECK` constraint**: you cannot follow yourself.
- **Indexes** on `posts.author_id` and `follows.followed_id` make the most common
  queries fast.

PostgreSQL is also free.

## Project structure

I split the code into layers. Each layer has one job:

```
app/
├── routes/        # HTTP: paths, status codes, turning errors into HTTP answers
├── use_cases/     # the rules (for example: only the author can delete a post)
├── contracts/     # abstract classes: what the use cases need from storage
├── repository/    # SQLAlchemy code that really talks to the database
├── models/        # the database tables (SQLAlchemy models)
├── schemas/       # Pydantic models for input and output (UserCreate, PostRead, ...)
├── dependencies.py  # connects everything with FastAPI Depends
├── security.py    # password hashing and JWT tokens
├── database.py    # engine, sessions, get_db
├── settings.py    # reads the .env file
└── main.py        # creates the FastAPI app
migrations/        # Alembic migrations
tests/             # pytest tests
ui/                # demo web page for the presentation
bruno/             # Bruno requests (API client)
postman/           # Postman collection
```

A request goes like this:
`route → use case → contract → repository → database`.
The use cases only know the contracts, not SQLAlchemy. This makes them easier to test
and to change later.

## Installation

### 1. What you need

- Python 3.12
- [uv](https://docs.astral.sh/uv/)
- PostgreSQL 16. I use [Postgres.app](https://postgresapp.com/) on my Mac.
  The `docker-compose.yml` file also works if you prefer Docker.

### 2. Get the code

```bash
git clone https://github.com/atiyehsoleimani/Blog-Platform.git
cd Blog-Platform
uv sync
```

### 3. Create the databases

Open `psql` as the `postgres` user and run:

```sql
CREATE USER blog WITH PASSWORD 'blog';
CREATE DATABASE blog OWNER blog;
CREATE DATABASE blog_test OWNER blog;
```

`blog` is for the app, `blog_test` is only for the tests.

### 4. Create the `.env` file

Copy the example file and change the values:

```bash
cp .env.example .env
```

```
DATABASE_URL=postgresql+psycopg://blog:blog@localhost:5432/blog
SECRET_KEY=put-a-long-random-text-here
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

### 5. Create the tables

```bash
uv run alembic upgrade head
DATABASE_URL=postgresql+psycopg://blog:blog@localhost:5432/blog_test uv run alembic upgrade head
```

The first line is for the app database, the second one for the test database.

### 6. Start the app

```bash
uv run fastapi dev app/main.py
```

The API runs on `http://127.0.0.1:8000`.
Check it: `http://127.0.0.1:8000/health` should answer `{"status": "ok", "database": "ok"}`.

## How to use it

### Swagger

Open **http://127.0.0.1:8000/docs**.

1. `POST /auth/register` to create a user.
2. Click the **Authorize** button. Write your **email** in the `username` field and your password.
3. Now you can call all routes that need a login (they have a lock icon).

### Demo UI

`ui/index.html` is a simple web page to show all features (register, login, posts,
pagination, follow/unfollow). On the right side it shows every request and the answer
from the API.

1. Start the API (see above).
2. Open `ui/index.html` in the browser (double click).
3. The dot at the top turns green when the API is reachable.

The API allows this page to call it with CORS (`CORSMiddleware` in `app/main.py`).

### Endpoints

**Auth**

| Method | Path | Login | Answers |
|---|---|---|---|
| POST | `/auth/register` | no | 201, 409 (email or username taken), 422 |
| POST | `/auth/login` | no | 200 (token), 401 |
| GET | `/auth/me` | yes | 200, 401 |

**Posts**

| Method | Path | Login | Answers |
|---|---|---|---|
| POST | `/posts` | yes | 201, 401, 422 |
| GET | `/posts/{post_id}` | no | 200, 404 |
| GET | `/users/{user_id}/posts?limit=5&offset=0` | no | 200, 404 (user not found), 422 |
| PATCH | `/posts/{post_id}` | yes, only author | 200, 401, 403, 404, 422 |
| DELETE | `/posts/{post_id}` | yes, only author | 204, 401, 403, 404 |

`limit` is 5 by default and can be 1 to 15. Posts come newest first.

**Follow**

| Method | Path | Login | Answers |
|---|---|---|---|
| POST | `/users/{user_id}/follow` | yes | 204, 400 (yourself), 404, 409 (already following) |
| DELETE | `/users/{user_id}/follow` | yes | 204, 400, 404 (not following) |
| GET | `/me/following?limit=5&offset=0` | yes | 200, 401 |

### Rules I decided

- Reading posts is public. Writing needs a login. Changing a post needs to be its author.
- The author of a post always comes from the token, never from the request body.
- Emails are saved in lower case, so `Mary@x.com` and `mary@x.com` are the same user.
- Users are never deleted (`RESTRICT`), so their posts stay.

### Postman / Bruno collection

- `postman/blog-platform.postman_collection.json`: import it in Postman.
- `bruno/`: the same requests for [Bruno](https://www.usebruno.com/).

Log in first, then paste your token into the **Auth** tab (Bearer Token).

## Tests

The integration tests use a **separate database** (`blog_test`), so they never touch
the real data. `tests/conftest.py` sets the test database before the app is loaded,
and empties the tables after every test.

Run all tests:

```bash
uv run pytest -v
```

**Unit tests** (no database, no HTTP):

- `tests/test_security.py`: password hashing and JWT tokens

**Integration tests** (the whole API with the test database):

- `tests/test_auth.py`: register, login, `/auth/me`
- `tests/test_post.py`: create, read, edit, delete, pagination, permissions
- `tests/test_follow.py`: follow, unfollow, my following list

## Future improvements

- Comments and likes
- Search in title and body
- Drafts and published posts
- Images and videos for posts (object storage, for example MinIO)
- A list of my followers (`/me/followers`)

## Use of AI tools

I used **Claude (Anthropic)** as a tutor during this project:

- to explain concepts I did not know (JWT, OAuth2, dependency injection, SOLID, CORS,
  race conditions, indexes, pagination),
- to review my code and point out bugs. Most of the time it told me where the problem
  was and why, and I wrote the fix myself,
- to help me debug error messages.

Parts that were **written by AI**, and that I read, ran and changed where needed:

- the demo page `ui/index.html` (HTML, CSS and JavaScript). It is only a client for
  showing the API in my presentation; the backend does not depend on it,
- the Bruno requests at the start of the project,
- a first draft of this README.

The texts of some demo posts I used in the presentation are AI-written short summaries
of scientific articles (with links to the sources). They are only demo data and are not
in this repository.

The application code in `app/` (models, repositories, use cases, routes) was written by me,
step by step, with explanations and code reviews from the AI.

## Author

Atiyeh Soleimani, ReDI School Munich, Back-end Development, Autumn 2026