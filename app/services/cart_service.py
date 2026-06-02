"""Servicio de Carrito: añadir, listar y quitar productos del carrito del usuario."""
from app.core.exceptions import NotFoundError
from app.models.cart import CartItem
from app.repositories.cart_repository import CartRepository
from app.repositories.product_repository import ProductRepository


class CartService:
    def __init__(self, cart_repo: CartRepository, product_repo: ProductRepository):
        self.cart_repo = cart_repo
        self.product_repo = product_repo

    def get_cart(self, user_id: int) -> list[CartItem]:
        return self.cart_repo.get_by_user(user_id)

    def add(self, user_id: int, product_id: int) -> CartItem:
        if self.product_repo.get_by_id(product_id) is None:
            raise NotFoundError(f"No existe el producto con id {product_id}.")
        item = self.cart_repo.get_item(user_id, product_id)
        if item is None:
            return self.cart_repo.create(CartItem(user_id=user_id, product_id=product_id, quantity=1))
        item.quantity += 1
        return self.cart_repo.update(item)

    def remove(self, user_id: int, product_id: int) -> None:
        item = self.cart_repo.get_item(user_id, product_id)
        if item is not None:
            self.cart_repo.delete(item)
