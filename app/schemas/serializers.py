"""
Serializadores: convierten objetos ORM al JSON EXACTO que espera el frontend.

- El id interno (entero) se expone como `_id` (string), como espera el Svelte.
- Productos en español: { _id, nombre, precio, imagen, activo }.
- Usuarios: { _id, username, role }  (nunca se expone la contraseña).
- Ítems de carrito: { productId: <producto completo>, quantity }.
"""
from app.models.cart import CartItem
from app.models.product import Product
from app.models.user import User


def serialize_product(p: Product) -> dict:
    return {
        "_id": str(p.id),
        "nombre": p.nombre,
        "precio": p.precio,
        "imagen": p.imagen or None,
        "activo": p.activo,
    }


def serialize_user(u: User) -> dict:
    return {"_id": str(u.id), "username": u.username, "role": u.role}


def serialize_cart_item(item: CartItem) -> dict:
    return {"productId": serialize_product(item.product), "quantity": item.quantity}
