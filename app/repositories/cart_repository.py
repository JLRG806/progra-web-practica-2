"""Repositorio de Carrito: acceso a datos de los ítems del carrito."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.cart import CartItem


class CartRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_user(self, user_id: int) -> list[CartItem]:
        return list(self.db.scalars(select(CartItem).where(CartItem.user_id == user_id)).all())

    def get_item(self, user_id: int, product_id: int) -> CartItem | None:
        return self.db.scalar(
            select(CartItem).where(CartItem.user_id == user_id, CartItem.product_id == product_id)
        )

    def create(self, item: CartItem) -> CartItem:
        self.db.add(item)
        self.db.commit()
        self.db.refresh(item)
        return item

    def update(self, item: CartItem) -> CartItem:
        self.db.commit()
        self.db.refresh(item)
        return item

    def delete(self, item: CartItem) -> None:
        self.db.delete(item)
        self.db.commit()
