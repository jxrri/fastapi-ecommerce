from datetime import datetime, timedelta, timezone
from typing import Any

import bcrypt
import jwt

from src.core.config import settings

# Roles permitidos (la tabla users también los restringe con un CheckConstraint)
USER_ROLE = 'user'
ADMIN_ROLE = 'admin'


def hash_password(password: str) -> str:
    """Genera el hash bcrypt (con salt aleatorio) de una contraseña en texto plano."""
    hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    return hashed.decode('utf-8')


def verify_password(password: str, hashed_password: str) -> bool:
    """Compara una contraseña en texto plano contra su hash bcrypt."""
    return bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8'))


def create_access_token(user_id: int, role: str) -> str:
    """Genera un JWT firmado con el id y el rol del usuario y su fecha de expiración."""
    now = datetime.now(timezone.utc)
    payload = {
        # PyJWT exige que el claim 'sub' sea un string
        'sub': str(user_id),
        'role': role,
        'iat': now,
        'exp': now + timedelta(minutes=settings.jwt_expire_minutes),
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str) -> dict[str, Any]:
    """Verifica la firma y la expiración del JWT y devuelve su contenido.

    Lanza `jwt.ExpiredSignatureError` si el token expiró y `jwt.InvalidTokenError`
    si la firma o el formato no son válidos.
    """
    return jwt.decode(
        token,
        settings.jwt_secret,
        algorithms=[settings.jwt_algorithm],
        options={'require': ['exp', 'sub']},
    )
