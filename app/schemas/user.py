"""Esquemas de validación de Usuarios (sin email; roles user/admin)."""
from typing import Literal

from pydantic import BaseModel, Field

RoleType = Literal["user", "admin"]


class UserCreateIn(BaseModel):
    """Creación por un admin: puede fijar el rol."""

    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6, max_length=128)
    role: RoleType = "user"


class UserUpdateIn(BaseModel):
    """Edición parcial: todos los campos opcionales."""

    username: str | None = Field(default=None, min_length=3, max_length=50)
    password: str | None = Field(default=None, min_length=6, max_length=128)
    role: RoleType | None = None
