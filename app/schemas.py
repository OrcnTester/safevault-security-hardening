from __future__ import annotations

from datetime import datetime
from pydantic import BaseModel, Field, constr

UsernameStr = constr(pattern=r"^[a-zA-Z0-9_]{3,32}$")
PasswordStr = constr(min_length=8, max_length=128)
TitleStr = constr(min_length=1, max_length=120)
SecretStr = constr(min_length=1, max_length=2000)


class RegisterRequest(BaseModel):
    username: UsernameStr = Field(..., description="Alphanumeric + underscore, 3–32 chars")
    password: PasswordStr


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    id: int
    username: str
    role: str
    created_at: datetime


class VaultItemCreate(BaseModel):
    title: TitleStr
    secret: SecretStr


class VaultItemOut(BaseModel):
    id: int
    owner_id: int
    title: str
    secret: str
    created_at: datetime
