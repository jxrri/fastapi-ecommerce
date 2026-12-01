from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

PASSWORD_MIN_LENGTH = 8

# bcrypt solo admite contraseñas de hasta 72 bytes
PASSWORD_MAX_BYTES = 72


class UserBase(BaseModel):

    email: EmailStr


class UserCreate(UserBase):
    """Datos de registro. El rol nunca lo envía el cliente."""

    password: str = Field(min_length=PASSWORD_MIN_LENGTH)

    @field_validator('password')
    @classmethod
    def validate_password_size(cls, value: str) -> str:
        if len(value.encode('utf-8')) > PASSWORD_MAX_BYTES:
            raise ValueError('La contraseña no puede superar los 72 bytes')
        return value


class UserLogin(UserCreate):
    """Datos de inicio de sesión: mismos campos y validaciones que el registro."""


class UserRead(UserBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    role: str
    created_at: datetime


class TokenRead(BaseModel):

    access_token: str
    token_type: str = 'bearer'
