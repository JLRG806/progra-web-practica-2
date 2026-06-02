"""
Excepciones de dominio y manejadores globales de errores.

La capa de servicios lanza excepciones de negocio agnósticas a HTTP
(NotFoundError, ConflictError, etc.). Aquí se registran los manejadores que
las traducen a respuestas HTTP limpias y con un formato JSON unificado:

    { "error": { "code": "NOT_FOUND", "message": "..." } }
"""
import logging

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

logger = logging.getLogger("uvicorn.error")


# --------------------------------------------------------------------------- #
# Excepciones de dominio (independientes de HTTP)
# --------------------------------------------------------------------------- #
class AppError(Exception):
    """Excepción base de la aplicación."""

    code = "APP_ERROR"
    status_code = status.HTTP_400_BAD_REQUEST

    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


class NotFoundError(AppError):
    code = "NOT_FOUND"
    status_code = status.HTTP_404_NOT_FOUND


class ConflictError(AppError):
    """Por ejemplo, intentar crear un usuario con un email ya existente."""

    code = "CONFLICT"
    status_code = status.HTTP_409_CONFLICT


class AuthenticationError(AppError):
    code = "UNAUTHORIZED"
    status_code = status.HTTP_401_UNAUTHORIZED


class AuthorizationError(AppError):
    code = "FORBIDDEN"
    status_code = status.HTTP_403_FORBIDDEN


class ValidationError(AppError):
    code = "VALIDATION_ERROR"
    status_code = status.HTTP_422_UNPROCESSABLE_ENTITY


# --------------------------------------------------------------------------- #
# Helper para construir la respuesta unificada
# --------------------------------------------------------------------------- #
def _error_response(status_code: int, code: str, message, extra: dict | None = None) -> JSONResponse:
    # El frontend lee `body.message`, así que el mensaje va en el nivel superior.
    body = {"message": message, "code": code}
    if extra:
        body.update(extra)
    return JSONResponse(status_code=status_code, content=body)


# --------------------------------------------------------------------------- #
# Registro de manejadores globales en la app
# --------------------------------------------------------------------------- #
def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def handle_app_error(_: Request, exc: AppError):
        # Errores de negocio controlados -> respuesta limpia.
        return _error_response(exc.status_code, exc.code, exc.message)

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(_: Request, exc: RequestValidationError):
        # Pydantic devuelve aquí los fallos de validación de entrada (422).
        # Se reempaqueta en el formato unificado conservando el detalle.
        return _error_response(
            status.HTTP_422_UNPROCESSABLE_ENTITY,
            "VALIDATION_ERROR",
            "Los datos enviados no son válidos.",
            extra={"details": exc.errors()},
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_error(_: Request, exc: Exception):
        # Red de seguridad: cualquier excepción no prevista se registra en el
        # log del servidor y se devuelve un 500 genérico (sin filtrar el stack).
        logger.exception("Error no controlado: %s", exc)
        return _error_response(
            status.HTTP_500_INTERNAL_SERVER_ERROR,
            "INTERNAL_ERROR",
            "Se ha producido un error interno en el servidor.",
        )
