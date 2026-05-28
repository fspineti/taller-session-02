# Backend – JWT Auth Service

A lightweight REST API built with **FastAPI** that provides JWT-based authentication.

## Features

| Feature | Detail |
|---|---|
| Language | Python 3.11 |
| Framework | FastAPI |
| Auth | JWT (HS256) via `python-jose` |
| Password hashing | argon2 via `passlib` + `argon2-cffi` |
| Dependency management | Poetry |
| Container runtime | Docker / Docker Compose |

---

## Project structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── auth.py        # JWT helpers (token creation, verification)
│   └── main.py        # FastAPI application & route definitions
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml     # Poetry project file
└── README.md
```

---

## Endpoints

### `POST /auth/login`

Authenticate with username and password and receive a token pair.

**Request body (JSON):**

```json
{
  "username": "admin",
  "password": "admin123"
}
```

**Response (200 OK):**

```json
{
  "access_token": "<JWT>",
  "refresh_token": "<JWT>",
  "token_type": "bearer",
  "expires_in": 300
}
```

> The `access_token` is valid for **300 seconds (5 minutes)**.  
> The `refresh_token` is valid for **86 400 seconds (24 hours)**.

---

### `POST /auth/refresh`

Exchange a valid refresh token for a new access token.

**Request body (JSON):**

```json
{
  "refresh_token": "<JWT refresh token>"
}
```

**Response (200 OK):**

```json
{
  "access_token": "<new JWT>",
  "token_type": "bearer",
  "expires_in": 300
}
```

---

### `GET /health`

Returns `{"status": "ok"}` – useful for Docker / load-balancer health checks.

---

## Running locally with Docker Compose

### Prerequisites

* [Docker](https://docs.docker.com/get-docker/) ≥ 24
* [Docker Compose](https://docs.docker.com/compose/install/) v2 (ships with Docker Desktop)

### Build & start

```bash
cd backend
docker compose up --build
```

The API will be available at <http://localhost:8000>.

Interactive API docs (Swagger UI) are available at <http://localhost:8000/docs>.

### Stop

```bash
docker compose down
```

---

## Running locally with Poetry (without Docker)

### Prerequisites

* Python 3.11+
* [Poetry](https://python-poetry.org/docs/#installation) ≥ 1.8

### Install dependencies

```bash
cd backend
poetry install
```

### Start the development server

```bash
poetry run uvicorn app.main:app --reload
```

The API will be available at <http://localhost:8000>.

---

## Quick usage example

```bash
# 1. Obtain tokens
curl -s -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}' | jq .

# 2. Copy the refresh_token from the response and refresh the access token
curl -s -X POST http://localhost:8000/auth/refresh \
  -H "Content-Type: application/json" \
  -d '{"refresh_token": "<paste refresh token here>"}' | jq .
```

---

## Configuration

The following constants in `app/auth.py` can be overridden (ideally via environment variables in production):

| Constant / Env Var | Default | Description |
|---|---|---|
| `SECRET_KEY` | *(hard-coded fallback)* | HMAC signing secret – **must** be set via the `SECRET_KEY` environment variable in production |
| `ACCESS_TOKEN_EXPIRE_SECONDS` | `300` | Access token lifetime in seconds |
| `REFRESH_TOKEN_EXPIRE_SECONDS` | `86400` | Refresh token lifetime in seconds |

> ⚠️ **Never use the default `SECRET_KEY` in a production environment.**  
> Replace it with a long, randomly generated string (e.g. `openssl rand -hex 32`).
