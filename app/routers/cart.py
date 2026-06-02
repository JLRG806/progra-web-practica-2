"""
Router de Carrito (del usuario autenticado).

- GET    /cart              -> ítems del carrito [{ productId: <producto>, quantity }].
- POST   /cart/add          -> JSON { productId }. Añade (o incrementa) un producto.
- DELETE /cart/{productId}  -> quita un producto del carrito.
"""
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.exceptions import ValidationError
from app.db.database import get_db
from app.dependencies.auth import get_current_user
from app.models.user import User
from app.repositories.cart_repository import CartRepository
from app.repositories.product_repository import ProductRepository
from app.schemas.serializers import serialize_cart_item
from app.services.cart_service import CartService

router = APIRouter(prefix="/cart", tags=["cart"])


class AddToCartIn(BaseModel):
    productId: str


def get_service(db: Session = Depends(get_db)) -> CartService:
    return CartService(CartRepository(db), ProductRepository(db))


def _parse_id(raw_id: str) -> int:
    try:
        return int(raw_id)
    except (TypeError, ValueError):
        raise ValidationError("El id del producto no es válido.")


@router.get("")
def get_cart(
    service: CartService = Depends(get_service),
    current_user: User = Depends(get_current_user),
):
    return [serialize_cart_item(i) for i in service.get_cart(current_user.id)]


@router.post("/add", status_code=201)
def add_to_cart(
    payload: AddToCartIn,
    service: CartService = Depends(get_service),
    current_user: User = Depends(get_current_user),
):
    service.add(current_user.id, _parse_id(payload.productId))
    return None


@router.delete("/{product_id}", status_code=204)
def remove_from_cart(
    product_id: str,
    service: CartService = Depends(get_service),
    current_user: User = Depends(get_current_user),
):
    service.remove(current_user.id, _parse_id(product_id))
    return None
