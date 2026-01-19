import os
import sys
import importlib
from fastapi.testclient import TestClient
import pytest


def _fresh_import_app():
    # Ensure env vars are set BEFORE importing app modules
    for mod in list(sys.modules.keys()):
        if mod == "app" or mod.startswith("app."):
            del sys.modules[mod]
    from app.main import app
    return app


@pytest.fixture(scope="session")
def client(tmp_path_factory):
    db_dir = tmp_path_factory.mktemp("db")
    db_path = db_dir / "test.db"

    os.environ["DATABASE_URL"] = f"sqlite:///{db_path}"
    os.environ["JWT_SECRET"] = "X" * 48
    os.environ["JWT_ISSUER"] = "safevault"
    os.environ["JWT_AUDIENCE"] = "safevault-users"
    os.environ["JWT_EXPIRES_MINUTES"] = "15"

    # Seed admin via startup hook
    os.environ["ADMIN_USERNAME"] = "admin"
    os.environ["ADMIN_PASSWORD"] = "AdminPass123!"

    app = _fresh_import_app()

    with TestClient(app) as c:
        yield c


def _register(client: TestClient, username: str, password: str):
    return client.post("/auth/register", json={"username": username, "password": password})


def _login(client: TestClient, username: str, password: str):
    return client.post(
        "/auth/login",
        data={"username": username, "password": password},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )


def _auth_header(token: str):
    return {"Authorization": f"Bearer {token}"}


def test_input_validation_rejects_bad_username(client: TestClient):
    r = _register(client, "a!", "StrongPass123!")
    assert r.status_code == 422


def test_sql_injection_payload_does_not_bypass_login(client: TestClient):
    # Create a normal user
    r = _register(client, "alice", "StrongPass123!")
    assert r.status_code == 201

    # SQLi-style payload should NOT authenticate
    inj_user = "alice' OR '1'='1"
    r2 = _login(client, inj_user, "whatever")
    assert r2.status_code == 401


def test_stored_xss_is_encoded_on_output(client: TestClient):
    _register(client, "bob", "StrongPass123!")
    login = _login(client, "bob", "StrongPass123!")
    assert login.status_code == 200
    token = login.json()["access_token"]

    payload = {"title": "note", "secret": "<script>alert(1)</script>"}
    created = client.post("/vault/items", json=payload, headers=_auth_header(token))
    assert created.status_code == 201
    item_id = created.json()["id"]

    fetched = client.get(f"/vault/items/{item_id}", headers=_auth_header(token))
    assert fetched.status_code == 200
    secret = fetched.json()["secret"]
    assert "<script>" not in secret
    assert "&lt;script&gt;" in secret


def test_rbac_admin_route_denies_non_admin(client: TestClient):
    _register(client, "charlie", "StrongPass123!")
    login = _login(client, "charlie", "StrongPass123!")
    token = login.json()["access_token"]

    r = client.get("/admin/health", headers=_auth_header(token))
    assert r.status_code == 403


def test_rbac_admin_route_allows_admin(client: TestClient):
    login = _login(client, "admin", "AdminPass123!")
    assert login.status_code == 200
    token = login.json()["access_token"]

    r = client.get("/admin/health", headers=_auth_header(token))
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_ownership_protection_blocks_other_user(client: TestClient):
    _register(client, "user1", "StrongPass123!")
    _register(client, "user2", "StrongPass123!")

    t1 = _login(client, "user1", "StrongPass123!").json()["access_token"]
    t2 = _login(client, "user2", "StrongPass123!").json()["access_token"]

    created = client.post(
        "/vault/items",
        json={"title": "t", "secret": "s"},
        headers=_auth_header(t1),
    )
    item_id = created.json()["id"]

    other = client.get(f"/vault/items/{item_id}", headers=_auth_header(t2))
    assert other.status_code == 403
