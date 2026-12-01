from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    # string de conexion con la base de datos
    database_url: str = 'postgresql+psycopg://username:password@localhost:5432/db_name'

    # Llave para firmar los JWT: obligatoria y sin valor por defecto para no fijarla
    # en el código. Con HS256 se recomiendan al menos 32 caracteres.
    jwt_secret: str = Field(min_length=32)

    # Algoritmo de firma y minutos de vigencia de cada token
    jwt_algorithm: str = 'HS256'
    jwt_expire_minutes: int = Field(default=60, gt=0)

    model_config = SettingsConfigDict(env_file='.env', extra='ignore')


settings = Settings()
