"""
Dependencias de seguridad reutilizables en los routers.

- get_current_user: extrae y valida el Bearer token, devuelve el usuario real.
- require_admin: además exige que el usuario tenga rol 'admin' (403 si no).

Se usan con Depends() en las rutas privadas. Las respuestas de error
(401 / 403) se generan lanzando excepciones de dominio.
"""
import jwt
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.exceptions import AuthenticationError, AuthorizationError
from app.core.security import decode_access_token
from app.db.database import get_db
from app.models.user import ROLE_ADMIN, User
from app.repositories.user_repository import UserRepository

# auto_error=False para poder lanzar nuestra propia excepción 401 unificada.
bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    if credentials is None or not credentials.credentials:
        raise AuthenticationError("Falta el token de autenticación.")

    try:
        payload = decode_access_token(credentials.credentials)
    except jwt.ExpiredSignatureError:
        raise AuthenticationError("El token ha expirado.")
    except jwt.PyJWTError:
        raise AuthenticationError("Token inválido.")

    user_id = payload.get("sub")
    if user_id is None:
        raise AuthenticationError("Token sin identificador de usuario.")

    user = UserRepository(db).get_by_id(int(user_id))
    if user is None:
        raise AuthenticationError("El usuario del token ya no existe.")

    return user


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != ROLE_ADMIN:
        raise AuthorizationError("Se requieren permisos de administrador.")
    return current_user
