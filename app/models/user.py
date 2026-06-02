"""Modelo ORM de Usuario (sin email: el frontend solo usa username y role)."""
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.database import Base

# El frontend usa los literales "user" y "admin".
ROLE_USER = "user"
ROLE_ADMIN = "admin"
VALID_ROLES = {ROLE_USER, ROLE_ADMIN}


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(20), default=ROLE_USER, nullable=False)
