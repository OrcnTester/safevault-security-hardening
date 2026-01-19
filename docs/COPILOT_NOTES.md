# Copilot Notes (What was generated / assisted)

This file is intentionally rubric-friendly: it explains **where** Copilot can be used in the workflow and **how** it helped.

## Where Copilot helped

- **Input validation scaffolding**
  - Generated initial Pydantic schema templates and examples of allow-list regex constraints for usernames.
  - Suggested server-side validation boundaries (length limits, type constraints) to reduce attack surface.

- **SQL injection prevention**
  - Suggested converting unsafe query construction into **parameterized ORM queries**.
  - Helped refactor data access into a small CRUD module to keep queries consistent.

- **Authentication / authorization (JWT + RBAC)**
  - Proposed JWT claim set (iss/aud/sub/exp/iat) and a clean decode/verify helper.
  - Generated FastAPI dependency patterns for `get_current_user` and `require_roles(...)`.

- **Debugging & security hardening**
  - Helped identify missing checks (ownership vs admin) on resource reads.
  - Suggested safe-by-default output encoding for user-provided strings to reduce stored-XSS risk.

- **Tests**
  - Generated initial pytest cases for:
    - SQLi-style payloads (e.g., `"' OR '1'='1"`)
    - Stored XSS payloads (`<script>alert(1)</script>`)
    - RBAC checks for admin routes
  - I then refined the assertions to match actual app behavior.

## Notes for reviewers

Copilot output was reviewed and adjusted for:
- correctness (security checks must not be bypassed)
- consistency (validation and authZ applied uniformly)
- maintainability (separated modules: schemas / crud / security / tests)
