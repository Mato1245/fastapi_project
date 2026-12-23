# Taskly

Tasky is a full stack to do app. Users register, log in and manage their own list of tasks in the browser. It is built with FastAPI, PostgreSQL and Jinja2 templates.

## Features

* Register, log in and log out
* JWT authentication, with the token stored in a cookie
* Add, edit and delete tasks
* Pages redirect to login when there is no valid token
* Separate databases for development, testing and production

## Tech stack

| Part | Tool |
|---|---|
| Backend | Python 3.12, FastAPI, Uvicorn |
| Database | PostgreSQL, SQLAlchemy |
| Authentication | JWT (`python-jose`) |
| Frontend | Jinja2, Bootstrap, JavaScript |
| Tests | pytest, `pytest-asyncio` |

## Project structure

```text
fastapi_project/
├── .env
├── requirements.txt
└── TodoApp/
    ├── main.py          # App entry point
    ├── database.py      # Database connection
    ├── models.py        # Database tables
    ├── routers/         # auth, todos, admin, users
    ├── templates/       # HTML pages
    ├── static/          # CSS and JavaScript
    └── test/            # pytest tests
```

## Getting started

Python 3.12 and a running PostgreSQL server.

1. From `fastapi_project`, create a virtual environment and install the packages:

   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. Create the databases:

   ```sql
   CREATE DATABASE todo_app_dev;
   CREATE DATABASE todo_app_test;
   ```

3. Create a `.env` file in `fastapi_project`:

   ```env
   APP_ENV=dev

   SECRET_KEY=replace_with_a_long_random_value
   ALGORITHM=HS256

   DB_USERNAME=postgres
   DB_PASSWORD=your_password
   DB_HOST=localhost
   DB_PORT=5432

   DB_NAME_DEV=todo_app_dev
   DB_NAME_TEST=todo_app_test
   DB_NAME_PROD=todo_app_db
   ```

   Generate a secret key with:

   ```bash
   python -c "import secrets; print(secrets.token_hex(32))"
   ```

   Keep `.env` out of Git.

4. Start the app from `fastapi_project`:

   ```bash
   uvicorn TodoApp.main:app --reload
   ```

## Main API endpoints

| Method | Path | Purpose |
|---|---|---|
| POST | `/auth/` | Register a user |
| POST | `/auth/token` | Log in and get a token |
| POST | `/todos/todo` | Add a task |
| PUT | `/todos/todo/{id}` | Update a task |
| DELETE | `/todos/todo/{id}` | Delete a task |

The full list is at <http://localhost:8000/docs> while the app is running.

## Running the tests

Tests use the database named in `DB_NAME_TEST`

```bash
pytest
```
