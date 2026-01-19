# Security Summary – SafeVault

This document provides a rubric-friendly summary of the security issues identified, fixes applied, and how to verify them.

## 1) Vulnerabilities identified

### SQL Injection (SQLi)
- **Risk:** user-controlled input could influence database queries if queries are built via string concatenation or unsafe interpolation.
- **Impact:** data exfiltration, privilege bypass, unauthorized data modification.

### Cross-Site Scripting (XSS)
- **Risk:** attacker-supplied text stored in the database can later be rendered in a UI (e.g., admin dashboard, logs viewer) without proper output encoding.
- **Impact:** session theft, unauthorized actions, content injection.

### Weak access control (AuthZ gaps)
- **Risk:** sensitive routes or resources accessible without strict authorization checks.
- **Impact:** privilege escalation, unauthorized access to other users’ data.

## 2) Fixes applied

### Secure input validation
- Implemented strict request schemas (`app/schemas.py`) with:
  - username allow-list regex (`^[a-zA-Z0-9_]{3,32}$`)
  - password length bounds (8–128)
  - title/secret size constraints
- Invalid inputs are rejected before reaching persistence/query logic.

### SQLi prevention
- Implemented all data access using SQLAlchemy ORM (`app/crud.py`).
- ORM-generated SQL uses **parameterized queries** (no string-built SQL).

### Authentication (JWT)
- JWT access tokens issued on `/auth/login` with:
  - issuer (`iss`), audience (`aud`)
  - expiration (`exp`) and issued-at (`iat`)
  - role (`role`) and user id (`uid`) claims
- Incoming requests validated via `HTTPBearer` + JWT verification.

### Authorization (RBAC + ownership)
- Role enforcement using dependency `require_roles("admin")`.
- Resource-level authorization on vault items: **owner OR admin**.

### XSS risk reduction
- API returns text fields via **output encoding** (`html.escape`) to reduce stored-XSS risk when values are later displayed in HTML UIs.

## 3) Tests to verify security

See `tests/test_security.py`.

Covers:
- Input validation failures
- SQLi payloads do not bypass authentication
- Stored XSS payload is returned encoded (no `<script>`)
- RBAC denies non-admin access to admin route
- Ownership protection denies reading another user’s vault item
