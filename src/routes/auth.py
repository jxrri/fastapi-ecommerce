from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from src.db.session import get_db
from src.schemas.user import TokenRead, UserCreate, UserLogin, UserRead
from src.services import user as user_service

router = APIRouter(tags=['Auth'])


@router.post('/register', response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register(payload: UserCreate, db: Session = Depends(get_db)) -> UserRead:
    return user_service.register_user(db, payload)


@router.post('/login', response_model=TokenRead)
def login(payload: UserLogin, db: Session = Depends(get_db)) -> TokenRead:
    return user_service.login_user(db, payload)
