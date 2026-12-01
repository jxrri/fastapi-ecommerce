from typing import Optional

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

import src.repositories.category as categories_repo
from src.models.category import Category
from src.schemas.category import CategoryCreate, CategoryUpdate

DUPLICATED_NAME_DETAIL = 'Ya existe una categoría con ese nombre'


def list_categories(db: Session) -> list[Category]:
    """Lista todas las categorías ordenadas por id."""
    return categories_repo.get_all(db)


def get_category(db: Session, category_id: int) -> Category:
    """Obtiene una categoría o responde 404 si no existe."""
    category = categories_repo.get_by_id(db, category_id)
    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail='La categoría no existe',
        )
    return category


def _ensure_unique_name(db: Session, name: str, current_id: Optional[int] = None) -> None:
    existing = categories_repo.get_by_name(db, name)
    if existing is not None and existing.id != current_id:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=DUPLICATED_NAME_DETAIL)


def create_category(db: Session, payload: CategoryCreate) -> Category:
    """Crea una categoría validando que el nombre no exista."""
    _ensure_unique_name(db, payload.name)

    try:
        category = categories_repo.create(db, payload.model_dump())
        db.commit()
    except IntegrityError:
        # Otra petición pudo guardar el mismo nombre entre la validación y el insert
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=DUPLICATED_NAME_DETAIL,
        ) from None

    db.refresh(category)
    return category


def update_category(db: Session, category_id: int, payload: CategoryUpdate) -> Category:
    """Actualiza solo los campos enviados por el cliente."""
    category = get_category(db, category_id)
    changes = payload.model_dump(exclude_unset=True)

    if 'name' in changes:
        if changes['name'] is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail='El nombre no puede estar vacío',
            )
        _ensure_unique_name(db, changes['name'], category_id)

    try:
        categories_repo.update(db, category, changes)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=DUPLICATED_NAME_DETAIL,
        ) from None

    db.refresh(category)
    return category


def delete_category(db: Session, category_id: int) -> None:
    """Elimina una categoría que no tenga productos asociados."""
    category = get_category(db, category_id)

    try:
        categories_repo.delete(db, category)
        db.commit()
    except IntegrityError:
        # La llave foránea de products impide borrar categorías en uso
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='No se puede eliminar la categoría porque tiene productos asociados',
        ) from None
