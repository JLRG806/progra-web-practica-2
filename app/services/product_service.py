"""Servicio de Productos: lógica de negocio sobre el repositorio."""
from app.core.exceptions import NotFoundError
from app.models.product import Product
from app.repositories.product_repository import ProductRepository


class ProductService:
    def __init__(self, repo: ProductRepository):
        self.repo = repo

    def list_products(self, name: str | None = None) -> list[Product]:
        return self.repo.get_all(name)

    def get_product(self, product_id: int) -> Product:
        product = self.repo.get_by_id(product_id)
        if product is None:
            raise NotFoundError(f"No existe el producto con id {product_id}.")
        return product

    def create_product(self, nombre: str, precio: float, imagen: str = "", activo: bool = True) -> Product:
        return self.repo.create(Product(nombre=nombre, precio=precio, imagen=imagen, activo=activo))

    def update_product(self, product_id: int, nombre: str, precio: float) -> Product:
        product = self.get_product(product_id)
        product.nombre = nombre
        product.precio = precio
        return self.repo.update(product)

    def delete_product(self, product_id: int) -> None:
        self.repo.delete(self.get_product(product_id))
