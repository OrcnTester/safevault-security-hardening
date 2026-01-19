from __future__ import annotations

from sqlalchemy.orm import Session
from sqlalchemy import select

from .models import User, VaultItem
from .security.passwords import hash_password, verify_password


def get_user_by_username(db: Session, username: str) -> User | None:
    # ORM parameterization prevents SQL injection
    stmt = select(User).where(User.username == username)
    return db.execute(stmt).scalars().first()


def get_user_by_id(db: Session, user_id: int) -> User | None:
    stmt = select(User).where(User.id == user_id)
    return db.execute(stmt).scalars().first()


def create_user(db: Session, *, username: str, password: str, role: str = "user") -> User:
    user = User(username=username, password_hash=hash_password(password), role=role)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate_user(db: Session, *, username: str, password: str) -> User | None:
    user = get_user_by_username(db, username)
    if user is None:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user


def create_vault_item(db: Session, *, owner_id: int, title: str, secret: str) -> VaultItem:
    item = VaultItem(owner_id=owner_id, title=title, secret=secret)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def get_vault_item(db: Session, *, item_id: int) -> VaultItem | None:
    stmt = select(VaultItem).where(VaultItem.id == item_id)
    return db.execute(stmt).scalars().first()
