"""
Router de Usuarios (CRUD con roles user/admin).

- GET    /users        -> admin.
- POST   /users        -> admin (crea con rol). JSON { username, password, role }.
- PUT    /users/{id}   -> el propio usuario o admin. JSON { username?, password?, role? }.
- DELETE /users/{id}   -> admin.
"""
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.exceptions import AuthorizationError, ValidationError
from app.db.database import get_db
from app.dependencies.auth import get_current_user, require_admin
from app.models.user import ROLE_ADMIN, User
from app.repositories.user_repository import UserRepository
from app.schemas.serializers import serialize_user
from app.schemas.user import UserCreateIn, UserUpdateIn
from app.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["users"])


def get_service(db: Session = Depends(get_db)) -> UserService:
    return UserService(UserRepository(db))


def _parse_id(raw_id: str) -> int:
    try:
        return int(raw_id)
    except (TypeError, ValueError):
        raise ValidationError("El id del usuario no es válido.")


@router.get("")
def list_users(service: UserService = Depends(get_service), _=Depends(require_admin)):
    return [serialize_user(u) for u in service.list_users()]


@router.post("", status_code=status.HTTP_201_CREATED)
def create_user(
    data: UserCreateIn,
    service: UserService = Depends(get_service),
    _=Depends(require_admin),
):
    return serialize_user(service.create_user(data))


@router.put("/{user_id}")
def update_user(
    user_id: str,
    data: UserUpdateIn,
    service: UserService = Depends(get_service),
    current_user: User = Depends(get_current_user),
):
    uid = _parse_id(user_id)
    if current_user.role != ROLE_ADMIN and current_user.id != uid:
        raise AuthorizationError("No puedes modificar otros usuarios.")
    if current_user.role != ROLE_ADMIN:
        data.role = None  # un usuario normal no cambia su propio rol
    return serialize_user(service.update_user(uid, data))


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: str,
    service: UserService = Depends(get_service),
    _=Depends(require_admin),
):
    service.delete_user(_parse_id(user_id))
    return None
