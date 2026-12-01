from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from src.db.session import get_db
from src.middlewares.auth import require_admin
from src.schemas.product import ProductCreate, ProductRead, ProductUpdate
from src.services import product as product_service

router = APIRouter(prefix='/products', tags=['Products'])


@router.get('', response_model=list[ProductRead])
def get_products(db: Session = Depends(get_db)) -> list[ProductRead]:
    return product_service.list_products(db)


@router.post(
    '',
    response_model=ProductRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
def create_product(product: ProductCreate, db: Session = Depends(get_db)) -> ProductRead:
    return product_service.create_product(db, product)


@router.put('/{product_id}', response_model=ProductRead, dependencies=[Depends(require_admin)])
def update_product(
    product_id: int, product: ProductUpdate, db: Session = Depends(get_db),
) -> ProductRead:
    return product_service.update_product(db, product_id, product)


@router.delete('/{product_id}', dependencies=[Depends(require_admin)])
def delete_product(product_id: int, db: Session = Depends(get_db)) -> dict[str, str]:
    product_service.delete_product(db, product_id)
    return {'message': 'Producto eliminado'}
