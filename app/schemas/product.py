"""
Esquemas de validación de Productos.

La CREACIÓN llega como multipart/form-data (subida de imagen), por lo que se
valida con parámetros Form en el router. La EDICIÓN llega como JSON { nombre,
precio } y se valida con este esquema Pydantic (devuelve 422 si no cumple).
"""
from pydantic import BaseModel, Field


class ProductUpdateIn(BaseModel):
    nombre: str = Field(..., min_length=1, max_length=120)
    precio: float = Field(..., ge=0)
