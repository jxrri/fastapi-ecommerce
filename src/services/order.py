from decimal import Decimal

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

import src.repositories.order as orders_repo
import src.repositories.product as products_repo
from src.core.security import ADMIN_ROLE
from src.models.order import Order
from src.schemas.order import OrderCreate
from src.schemas.user import UserRead


def create_order(db: Session, user_id: int, payload: OrderCreate) -> Order:
    """Crea una orden y descuenta el stock en una sola transacción.

    Si algún producto no existe, está inactivo o no tiene stock suficiente se revierte
    todo: no se guarda la orden ni se modifica el stock de ningún producto.
    """
    product_ids = [item.product_id for item in payload.items]
    if len(product_ids) != len(set(product_ids)):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='La orden tiene productos repetidos; envía cada producto una sola vez',
        )

    try:
        products = {
            product.id: product
            for product in products_repo.get_by_ids_for_update(db, product_ids)
        }

        # Primero se valida todo; solo después se modifica el stock
        order_items = []
        total_amount = Decimal('0.00')
        for item in payload.items:
            product = products.get(item.product_id)
            if product is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f'El producto {item.product_id} no existe',
                )
            if not product.is_active:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f'El producto {product.id} no está disponible',
                )
            if product.stock < item.quantity:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=(
                        f'Stock insuficiente para el producto {product.id}: '
                        f'disponible {product.stock}, solicitado {item.quantity}'
                    ),
                )

            # Se guarda el precio actual para que la orden no cambie si el precio varía
            order_items.append({
                'product_id': product.id,
                'quantity': item.quantity,
                'unit_price': product.price,
            })
            total_amount += product.price * item.quantity

        for item in payload.items:
            product = products[item.product_id]
            products_repo.update(db, product, {'stock': product.stock - item.quantity})

        order = orders_repo.create(db, user_id, total_amount, order_items)
        db.commit()
    except Exception:
        # Revierte cualquier cambio parcial y libera los bloqueos antes de propagar el error
        db.rollback()
        raise

    return orders_repo.get_by_id(db, order.id)


def list_orders(db: Session, current_user: UserRead) -> list[Order]:
    """Lista las órdenes del usuario autenticado; un admin ve todas."""
    if current_user.role == ADMIN_ROLE:
        return orders_repo.get_all(db)
    return orders_repo.get_by_user(db, current_user.id)


def get_order(db: Session, order_id: int, current_user: UserRead) -> Order:
    """Obtiene una orden si pertenece al usuario autenticado o si este es admin."""
    order = orders_repo.get_by_id(db, order_id)
    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='La orden no existe')

    if order.user_id != current_user.id and current_user.role != ADMIN_ROLE:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail='No tienes permisos para ver esta orden',
        )
    return order
