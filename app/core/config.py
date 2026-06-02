"""
Configuración central de la aplicación.

Toda la configuración sensible (clave secreta del JWT, tiempo de expiración,
orígenes CORS permitidos, URL de la base de datos) se lee de variables de
entorno o de un archivo .env. NUNCA se escriben valores secretos en el código.
"""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # --- Aplicación ---
    APP_NAME: str = "Backend Práctica 2 - Productos & Usuarios"
    API_PREFIX: str = "/api"

    # --- Base de datos ---
    # Por defecto SQLite en un fichero local. Para usar PostgreSQL basta con
    # cambiar esta variable de entorno (p. ej. postgresql+psycopg://...).
    DATABASE_URL: str = "sqlite:///./app.db"

    # --- Seguridad / JWT ---
    # En producción DEBE definirse en el .env. El valor por defecto solo sirve
    # para arrancar en desarrollo y es intencionadamente inseguro.
    SECRET_KEY: str = "CAMBIAME-en-produccion-usa-una-clave-larga-y-aleatoria"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # --- CORS ---
    # Orígenes desde los que el frontend Svelte hará peticiones.
    # Vite suele servir en 5173; añade aquí el de despliegue si lo tienes.
    CORS_ORIGINS: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
    ]

    # --- Datos de siembra (usuario admin inicial) ---
    SEED_ADMIN_USERNAME: str = "admin"
    SEED_ADMIN_PASSWORD: str = "admin1234"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    """Devuelve una única instancia de Settings (cacheada)."""
    return Settings()


settings = get_settings()
