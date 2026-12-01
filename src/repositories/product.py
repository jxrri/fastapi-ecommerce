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
