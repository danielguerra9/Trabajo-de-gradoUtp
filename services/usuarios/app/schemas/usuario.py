from typing import Literal, Optional
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field, SecretStr

EMAIL = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
CONFIG = ConfigDict(extra="forbid", populate_by_name=True)


class UsuarioCreate(BaseModel):
    model_config = CONFIG

    username: str = Field(min_length=3, max_length=50)
    nombre: str = Field(min_length=2, max_length=100)
    email: str = Field(pattern=EMAIL, max_length=150)
    password: SecretStr = Field(min_length=8, max_length=1024)
    rol: Literal["administrador", "encargado"]
    sucursal_id: Optional[int] = None


class UsuarioUpdate(BaseModel):
    model_config = CONFIG

    nombre: str = Field(min_length=2, max_length=100)
    email: str = Field(pattern=EMAIL, max_length=150)
    password: Optional[SecretStr] = Field(default=None, min_length=8, max_length=1024)
    rol: Literal["administrador", "encargado"]
    sucursal_id: Optional[int] = None


class UsuarioResponse(BaseModel):
    id: UUID
    username: str
    nombre: str
    email: str
    rol: Optional[str] = None
    sucursal_id: Optional[int] = None
    sucursal: Optional[str] = None
    activo: bool
    bloqueado: bool
    estado: str
