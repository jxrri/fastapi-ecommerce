from fastapi import APIRouter

# Routes
from src.routes.auth import router as auth_router
from src.routes.products import router as products_router
from src.routes.categories import router as categories_router
from src.routes.orders import router as orders_router

router = APIRouter()
router.include_router(auth_router)
router.include_router(products_router)
router.include_router(categories_router)
router.include_router(orders_router)
