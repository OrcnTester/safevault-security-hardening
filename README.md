# SafeVault – Security Hardening (JWT + RBAC + SQLi/XSS fixes + Tests)

A minimal, review-friendly reference implementation for the **SafeVault** security assignment.

## What’s included

- **Secure input validation** using Pydantic schemas (allow-lists, length limits, type checks).
- **SQL injection prevention** using SQLAlchemy ORM parameterized queries (no string-built SQL).
- **Authentication** with JWT access tokens.
- **Authorization / RBAC** via role claims (`user`, `admin`) enforced with FastAPI dependencies.
- **XSS risk reduction** by **encoding/sanitizing stored text on output** (safe-by-default API responses).
- **Automated tests** (pytest) covering validation, SQLi attempts, XSS payload handling, and RBAC.

> Note: This repo is structured to map cleanly to the rubric items in the assignment.

## Quickstart

### 1) Create a virtualenv and install deps

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
```

### 2) Configure env

Copy `.env.example` to `.env` and adjust if needed:

```bash
cp .env.example .env
```

### 3) Run the API

```bash
uvicorn app.main:app --reload
```

Open docs:
- Swagger UI: http://127.0.0.1:8000/docs

### 4) Run tests

```bash
pytest -q
```

## API overview

- `POST /auth/register` – create a user (default role: `user`).
- `POST /auth/login` – returns a JWT access token.
- `POST /vault/items` – create a vault item (auth required).
- `GET /vault/items/{item_id}` – read item (auth required; owner or admin).
- `GET /admin/health` – admin-only route.

## Security summary (rubric-friendly)

See: **docs/SECURITY_SUMMARY.md**

## Copilot usage (rubric-friendly)

See: **docs/COPILOT_NOTES.md**
