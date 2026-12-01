from sqlalchemy import (
    CheckConstraint,
    Column,
    ForeignKey,
    Integer,
    Numeric,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from src.db.session import Base


class OrderItem(Base):

    # Nombre de la tabla
    __tablename__ = 'order_items'

    # Definicion de reglas
    __table_args__ = (
        # Un mismo producto no puede repetirse dentro de una orden
        UniqueConstraint('order_id', 'product_id', name='uq_order_items_order_product'),
        CheckConstraint('quantity > 0', name='ck_order_items_quantity_positive'),
    )

    # Columnas
    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey('orders.id'), nullable=False)
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False, index=True)
    quantity = Column(Integer, nullable=False)
    # Precio del producto al momento de la compra
    unit_price = Column(Numeric(10, 2), nullable=False)

    # Orden a la que pertenece el ítem
    order = relationship('Order', back_populates='items')
