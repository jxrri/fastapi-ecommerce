from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

import src.repositories.product as products_repo
from src.models.product import Product
from src.schemas.product import ProductCreate, ProductUpdate
from src.services import category as category_service

# Columnas NOT NULL que el cliente podría intentar dejar en null en un update parcial
NON_NULLABLE_FIELDS = ('name', 'price', 'stock', 'category_id', 'is_active')


def list_products(db: Session) -> list[Product]:
    """Lista todos los productos ordenados por id."""
    return products_repo.get_all(db)


def get_product(db: Session, product_id: int) -> Product:
    """Obtiene un producto o responde 404 si no existe."""
    product = products_repo.get_by_id(db, product_id)
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail='El producto no existe',
        )
    return product


def create_product(db: Session, payload: ProductCreate) -> Product:
    """Crea un producto validando que su categoría exista."""
    category_service.get_category(db, payload.category_id)

    product = products_repo.create(db, payload.model_dump())
    db.commit()
    db.refresh(product)
    return product


def update_product(db: Session, product_id: int, payload: ProductUpdate) -> Product:
    """Actualiza solo los campos enviados por el cliente."""
    product = get_product(db, product_id)
    changes = payload.model_dump(exclude_unset=True)

    null_fields = [
        field for field in NON_NULLABLE_FIELDS if field in changes and changes[field] is None
    ]
    if null_fields:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Estos campos no pueden ser nulos: {', '.join(null_fields)}",
        )

    if 'category_id' in changes:
        category_service.get_category(db, changes['category_id'])

    products_repo.update(db, product, changes)
    db.commit()
    db.refresh(product)
    return product


def delete_product(db: Session, product_id: int) -> None:
    """Elimina un producto que no forme parte de ninguna orden."""
    product = get_product(db, product_id)

    try:
        products_repo.delete(db, product)
        db.commit()
    except IntegrityError:
        # La llave foránea de order_items protege el historial de compras
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                'No se puede eliminar un producto que forma parte de órdenes; '
                'desactívalo con is_active=false'
            ),
        ) from None
