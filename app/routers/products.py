"""
Router de Productos: GET/POST/PUT/DELETE en /productos.

- GET   /productos        -> autenticado (soporta ?name= para buscar).
- POST  /productos        -> admin. multipart/form-data (nombre, precio, imagen, activo).
- PUT   /productos/{id}   -> admin. JSON { nombre, precio }.
- DELETE /productos/{id}  -> admin.
"""
from fastapi import APIRouter, Depends, File, Form, Request, UploadFile, status
from sqlalchemy.orm import Session

from app.core.exceptions import ValidationError
from app.core.files import save_upload
from app.db.database import get_db
from app.dependencies.auth import get_current_user, require_admin
from app.repositories.product_repository import ProductRepository
from app.schemas.product import ProductUpdateIn
from app.schemas.serializers import serialize_product
from app.services.product_service import ProductService

router = APIRouter(prefix="/productos", tags=["productos"])


def get_service(db: Session = Depends(get_db)) -> ProductService:
    return ProductService(ProductRepository(db))


def _parse_id(raw_id: str) -> int:
    try:
        return int(raw_id)
    except (TypeError, ValueError):
        raise ValidationError("El id del producto no es válido.")


@router.get("")
def list_products(
    name: str | None = None,
    service: ProductService = Depends(get_service),
    _=Depends(get_current_user),
):
    return [serialize_product(p) for p in service.list_products(name)]


@router.post("", status_code=status.HTTP_201_CREATED)
def create_product(
    request: Request,
    nombre: str = Form(..., min_length=1),
    precio: float = Form(..., ge=0),
    activo: bool = Form(True),
    imagen: UploadFile | None = File(None),
    service: ProductService = Depends(get_service),
    _=Depends(require_admin),
):
    imagen_url = save_upload(imagen, str(request.base_url)) if imagen else ""
    product = service.create_product(nombre=nombre, precio=precio, imagen=imagen_url, activo=activo)
    return serialize_product(product)


@router.put("/{product_id}")
def update_product(
    product_id: str,
    data: ProductUpdateIn,
    service: ProductService = Depends(get_service),
    _=Depends(require_admin),
):
    product = service.update_product(_parse_id(product_id), data.nombre, data.precio)
    return serialize_product(product)


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(
    product_id: str,
    service: ProductService = Depends(get_service),
    _=Depends(require_admin),
):
    service.delete_product(_parse_id(product_id))
    return None
