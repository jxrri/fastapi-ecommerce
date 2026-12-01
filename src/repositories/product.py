from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.models.product import Product


def get_all(db: Session) -> list[Product]:
    """Obtener todos los productos"""

    # SELECT * FROM products ORDER BY id
    return list(db.scalars(select(Product).order_by(Product.id)))


def get_by_id(db: Session, product_id: int) -> Optional[Product]:
    """Obtener producto por id"""

    return db.get(Product, product_id)


def get_by_ids_for_update(db: Session, product_ids: list[int]) -> list[Product]:
    """Obtener productos por id bloqueando sus filas hasta que termine la transacción.

    SELECT ... FOR UPDATE evita que dos compras simultáneas descuenten el mismo stock.
    Ordenar por id hace que las transacciones bloqueen las filas en el mismo orden y
    evita deadlocks; populate_existing refresca objetos que ya estuvieran en la sesión.
    """

    query = (
        select(Product)
        .where(Product.id.in_(product_ids))
        .order_by(Product.id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    return list(db.scalars(query))


def create(db: Session, data: dict) -> Product:
    """Crear nuevo producto (is_active es True por defecto en el modelo)"""

    product = Product(**data)

    # Equivalente a insert; flush envía el cambio sin confirmar la transacción
    db.add(product)
    db.flush()
    return product


def update(db: Session, product: Product, changes: dict) -> Product:
    """Actualizar producto con los campos recibidos"""

    for key, value in changes.items():
        setattr(product, key, value)
    db.flush()
    return product


def delete(db: Session, product: Product) -> None:
    """Eliminar producto"""

    db.delete(product)
    db.flush()
