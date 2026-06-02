"""Esquemas de autenticación (validación de entrada del login y el registro)."""
from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    username: str = Field(..., min_length=1)
    password: str = Field(..., min_length=1)


class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6, max_length=128)


# La respuesta del login es simplemente { "token": "<jwt>" }, por eso no se
# necesita un esquema de salida: el router devuelve ese dict directamente.
