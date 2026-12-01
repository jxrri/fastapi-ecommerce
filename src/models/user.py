from sqlalchemy import CheckConstraint, Column, DateTime, Integer, String, func

from src.db.session import Base


class User(Base):

    # Nombre de la tabla
    __tablename__ = 'users'

    # Solo se permiten los roles 'user' y 'admin'
    __table_args__ = (
        CheckConstraint("role IN ('user', 'admin')", name='ck_users_role_valid'),
    )

    # Columnas
    id = Column(Integer, primary_key=True)
    email = Column(String(255), unique=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(50), nullable=False, default='user', server_default='user')
    created_at = Column(DateTime, nullable=False, server_default=func.now())
