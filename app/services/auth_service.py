"""Servicio de autenticación: verifica credenciales y emite el JWT."""
from app.core.exceptions import AuthenticationError
from app.core.security import create_access_token, verify_password
from app.repositories.user_repository import UserRepository


class AuthService:
    def __init__(self, repo: UserRepository):
        self.repo = repo

    def login(self, username: str, password: str) -> str:
        user = self.repo.get_by_username(username)
        if user is None or not verify_password(password, user.hashed_password):
            raise AuthenticationError("Credenciales incorrectas.")
        return create_access_token(user_id=user.id, username=user.username, role=user.role)
