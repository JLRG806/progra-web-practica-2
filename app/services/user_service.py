"""Servicio de Usuarios: lógica de negocio (registro, alta por admin, edición)."""
from app.core.exceptions import ConflictError, NotFoundError
from app.core.security import hash_password
from app.models.user import ROLE_USER, User
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreateIn, UserUpdateIn


class UserService:
    def __init__(self, repo: UserRepository):
        self.repo = repo

    def list_users(self) -> list[User]:
        return self.repo.get_all()

    def get_user(self, user_id: int) -> User:
        user = self.repo.get_by_id(user_id)
        if user is None:
            raise NotFoundError(f"No existe el usuario con id {user_id}.")
        return user

    def register(self, username: str, password: str) -> User:
        """Registro público: siempre rol 'user' (no permite auto-asignarse admin)."""
        if self.repo.get_by_username(username):
            raise ConflictError("El nombre de usuario ya está en uso.")
        return self.repo.create(
            User(username=username, hashed_password=hash_password(password), role=ROLE_USER)
        )

    def create_user(self, data: UserCreateIn) -> User:
        """Alta por un admin: puede fijar el rol."""
        if self.repo.get_by_username(data.username):
            raise ConflictError("El nombre de usuario ya está en uso.")
        return self.repo.create(
            User(username=data.username, hashed_password=hash_password(data.password), role=data.role)
        )

    def update_user(self, user_id: int, data: UserUpdateIn) -> User:
        user = self.get_user(user_id)
        if data.username and data.username != user.username:
            if self.repo.get_by_username(data.username):
                raise ConflictError("El nombre de usuario ya está en uso.")
            user.username = data.username
        if data.password:
            user.hashed_password = hash_password(data.password)
        if data.role:
            user.role = data.role
        return self.repo.update(user)

    def delete_user(self, user_id: int) -> None:
        self.repo.delete(self.get_user(user_id))
