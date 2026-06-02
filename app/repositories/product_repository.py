"""Repositorio de Productos: único lugar con acceso a datos de productos."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.product import Product


class ProductRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_all(self, name: str | None = None) -> list[Product]:
        stmt = select(Product)
        if name:
            stmt = stmt.where(Product.nombre.ilike(f"%{name}%"))
        return list(self.db.scalars(stmt).all())

    def get_by_id(self, product_id: int) -> Product | None:
        return self.db.get(Product, product_id)

    def create(self, product: Product) -> Product:
        self.db.add(product)
        self.db.commit()
        self.db.refresh(product)
        return product

    def update(self, product: Product) -> Product:
        self.db.commit()
        self.db.refresh(product)
        return product

    def delete(self, product: Product) -> None:
        self.db.delete(product)
        self.db.commit()

    def count(self) -> int:
        return self.db.query(Product).count()
