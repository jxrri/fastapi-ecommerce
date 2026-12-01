from decimal import Decimal
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from src.models.order import Order
from src.models.order_item import OrderItem


def get_all(db: Session) -> list[Order]:
    """Obtener todas las órdenes con sus ítems"""

    query = select(Order).options(selectinload(Order.items)).order_by(Order.id)
    return list(db.scalars(query))


def get_by_user(db: Session, user_id: int) -> list[Order]:
    """Obtener las órdenes de un usuario con sus ítems"""

    query = (
        select(Order)
        .options(selectinload(Order.items))
        .where(Order.user_id == user_id)
        .order_by(Order.id)
    )
    return list(db.scalars(query))


def get_by_id(db: Session, order_id: int) -> Optional[Order]:
    """Obtener una orden por id con sus ítems"""

    query = select(Order).options(selectinload(Order.items)).where(Order.id == order_id)
    return db.scalar(query)


def create(db: Session, user_id: int, total_amount: Decimal, items: list[dict]) -> Order:
    """Crear una orden con sus ítems; el servicio confirma la transacción"""

    order = Order(
        user_id=user_id,
        total_amount=total_amount,
        items=[OrderItem(**item) for item in items],
    )
    db.add(order)
    db.flush()
    return order
