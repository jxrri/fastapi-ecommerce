from typing import Optional

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

import src.repositories.user as users_repo
from src.core.security import (
    USER_ROLE,
    create_access_token,
    hash_password,
    verify_password,
)
from src.models.user import User
from src.schemas.user import TokenRead, UserCreate, UserLogin


def register_user(db: Session, payload: UserCreate) -> User:
    """Registra un usuario nuevo con rol 'user' y la contraseña cifrada con bcrypt."""
    if users_repo.get_by_email(db, payload.email):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail='El email ya está registrado',
        )

    try:
        user = users_repo.create(db, {
            'email': payload.email,
            'hashed_password': hash_password(payload.password),
            'role': USER_ROLE,
        })
        db.commit()
    except IntegrityError:
        # Otra petición pudo registrar el mismo email entre la validación y el insert
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail='El email ya está registrado',
        ) from None

    db.refresh(user)
    return user


def login_user(db: Session, payload: UserLogin) -> TokenRead:
    """Valida las credenciales y devuelve un JWT firmado."""
    user = users_repo.get_by_email(db, payload.email)

    # Mismo mensaje para email inexistente o contraseña incorrecta: no revela qué falló
    if user is None or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Email o contraseña incorrectos',
            headers={'WWW-Authenticate': 'Bearer'},
        )

    return TokenRead(access_token=create_access_token(user.id, user.role))


def get_user(db: Session, user_id: int) -> Optional[User]:
    """Obtiene un usuario por id o None si no existe."""
    return users_repo.get_by_id(db, user_id)
