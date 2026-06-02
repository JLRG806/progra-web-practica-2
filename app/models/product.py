"""Modelo ORM de Producto (campos alineados con el frontend: nombre, precio, imagen, activo)."""
from sqlalchemy import Boolean, Float, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.database import Base


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    nombre: Mapped[str] = mapped_column(String(120), index=True, nullable=False)
    precio: Mapped[float] = mapped_column(Float, nullable=False)
    # URL de la imagen subida (vacío si no hay).
    imagen: Mapped[str] = mapped_column(String(500), default="", nullable=False)
    # Estado activo/no activo que muestra el listado.
    activo: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
