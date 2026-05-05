"""User ORM model and request/response Pydantic schemas."""

from __future__ import annotations

import datetime as dt

from pydantic import BaseModel, ConfigDict, EmailStr, Field
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin


# ----- ORM model (SQLAlchemy) -----
class User(Base, TimestampMixin):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(320), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(60), nullable=False)
    is_active: Mapped[bool] = mapped_column(default=True, nullable=False)


# ----- I/O schemas (Pydantic) -----
class CreateUserRequest(BaseModel):
    """Request body for POST /v1/users."""

    email: EmailStr = Field(..., description="Unique email address.")
    name: str = Field(..., min_length=1, max_length=120, description="Display name.")
    password: str = Field(..., min_length=12, max_length=128, description="Plaintext password — hashed before storage.")


class UpdateUserRequest(BaseModel):
    """Request body for PATCH /v1/users/{id}."""

    name: str | None = Field(None, min_length=1, max_length=120)
    is_active: bool | None = None


class UserResponse(BaseModel):
    """Response body for any endpoint returning a user."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    name: str
    is_active: bool
    created_at: dt.datetime
    updated_at: dt.datetime
