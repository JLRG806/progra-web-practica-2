"""
Siembra inicial (solo si la BD está vacía): un admin, un usuario normal y unos
productos de ejemplo. Escribe en la BD real vía repositorios (sin datos simulados).
"""
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import hash_password
from app.models.product import Product
from app.models.user import ROLE_ADMIN, ROLE_USER, User
from app.repositories.product_repository import ProductRepository
from app.repositories.user_repository import UserRepository


def seed(db: Session) -> None:
    user_repo = UserRepository(db)
    product_repo = ProductRepository(db)

    if user_repo.count() == 0:
        user_repo.create(User(
            username=settings.SEED_ADMIN_USERNAME,
            hashed_password=hash_password(settings.SEED_ADMIN_PASSWORD),
            role=ROLE_ADMIN,
        ))
        user_repo.create(User(
            username="usuario",
            hashed_password=hash_password("usuario1234"),
            role=ROLE_USER,
        ))

    if product_repo.count() == 0:
        product_repo.create(Product(nombre="Teclado mecánico", precio=49.99, activo=True))
        product_repo.create(Product(nombre="Ratón inalámbrico", precio=29.50, activo=True))
        product_repo.create(Product(nombre="Monitor 27\"", precio=219.00, activo=False))
