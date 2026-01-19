from __future__ import annotations

import os
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from .database import engine, Base, get_db
from . import schemas
from .crud import (
    get_user_by_username,
    create_user,
    authenticate_user,
    create_vault_item,
    get_vault_item,
)
from .security.jwt import create_access_token
from .security.dependencies import get_current_user, require_roles
from .models import User
from .utils import escape_for_display


app = FastAPI(title="SafeVault", version="1.0.0")


@app.on_event("startup")
def on_startup() -> None:
    # Create tables
    Base.metadata.create_all(bind=engine)

    # Optional: seed an admin user for demos/tests
    admin_username = os.getenv("ADMIN_USERNAME")
    admin_password = os.getenv("ADMIN_PASSWORD")
    if admin_username and admin_password:
        # Only create if missing
        from .database import SessionLocal

        db = SessionLocal()
        try:
            existing = get_user_by_username(db, admin_username)
            if existing is None:
                create_user(db, username=admin_username, password=admin_password, role="admin")
        finally:
            db.close()


@app.post("/auth/register", response_model=schemas.UserOut, status_code=201)
def register(payload: schemas.RegisterRequest, db: Session = Depends(get_db)):
    if get_user_by_username(db, payload.username):
        raise HTTPException(status_code=400, detail="Username already exists")
    user = create_user(db, username=payload.username, password=payload.password, role="user")
    return user


@app.post("/auth/login", response_model=schemas.TokenResponse)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = authenticate_user(db, username=form.username, password=form.password)
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    token = create_access_token(subject=user.username, role=user.role, user_id=user.id)
    return schemas.TokenResponse(access_token=token)


@app.post("/vault/items", response_model=schemas.VaultItemOut, status_code=201)
def create_item(
    payload: schemas.VaultItemCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = create_vault_item(db, owner_id=current_user.id, title=payload.title, secret=payload.secret)
    return schemas.VaultItemOut(
        id=item.id,
        owner_id=item.owner_id,
        title=escape_for_display(item.title),
        secret=escape_for_display(item.secret),
        created_at=item.created_at,
    )


@app.get("/vault/items/{item_id}", response_model=schemas.VaultItemOut)
def read_item(
    item_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = get_vault_item(db, item_id=item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Not found")

    # RBAC / ownership: owner or admin
    if item.owner_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Forbidden")

    return schemas.VaultItemOut(
        id=item.id,
        owner_id=item.owner_id,
        title=escape_for_display(item.title),
        secret=escape_for_display(item.secret),
        created_at=item.created_at,
    )


@app.get("/admin/health")
def admin_health(_admin: User = Depends(require_roles("admin"))):
    return {"status": "ok"}
