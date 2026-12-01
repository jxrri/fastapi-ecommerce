import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from src.core.security import decode_access_token
from src.db.session import get_db
from src.schemas.user import UserRead
from src.services import user as user_service

ADMIN_ROLE = 'admin'

# auto_error=False para responder 401 (y no 403) cuando falta el header Authorization.
# Registrar el esquema también habilita el botón "Authorize" en /docs.
bearer_scheme = HTTPBearer(auto_error=False, description='JWT obtenido en POST /login')


def _unauthorized(detail: str) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
        headers={'WWW-Authenticate': 'Bearer'},
    )


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> UserRead:
    """Valida el JWT del header `Authorization: Bearer <token>` y devuelve al usuario.

    Se usa como dependencia solo en las rutas protegidas, así /login, /register
    y /docs siguen siendo públicas.
    """
    if credentials is None:
        raise _unauthorized('No se envió el token de autenticación')

    try:
        payload = decode_access_token(credentials.credentials)
        user_id = int(payload['sub'])
    except jwt.ExpiredSignatureError:
        raise _unauthorized('El token ha expirado') from None
    except (jwt.InvalidTokenError, ValueError):
        raise _unauthorized('Token inválido') from None

    # El rol se consulta en la base de datos en cada petición para que un cambio
    # de rol (o un usuario eliminado) se aplique sin esperar a que el token expire
    user = user_service.get_user(db, user_id)
    if user is None:
        raise _unauthorized('Token inválido')

    return UserRead.model_validate(user)


def require_admin(current_user: UserRead = Depends(get_current_user)) -> UserRead:
    """Permite continuar solo a usuarios autenticados con rol admin."""
    if current_user.role != ADMIN_ROLE:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail='No tienes permisos para realizar esta acción',
        )
    return current_user
