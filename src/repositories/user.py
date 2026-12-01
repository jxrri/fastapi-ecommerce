from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.models.user import User


def get_by_id(db: Session, user_id: int) -> Optional[User]:
    """Obtener usuario por id"""

    return db.get(User, user_id)


def get_by_email(db: Session, email: str) -> Optional[User]:
    """Obtener usuario por email"""

    return db.scalar(select(User).where(User.email == email))


def create(db: Session, data: dict) -> User:
    """Crear usuario; el servicio decide cuándo confirmar la transacción"""

    user = User(**data)
    db.add(user)
    db.flush()
    return user
