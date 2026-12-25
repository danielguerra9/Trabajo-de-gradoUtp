from typing import Literal, Optional
from uuid import UUID
from pydantic import BaseModel, ConfigDict


class TokenResponse(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"


class TokenClaims(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        populate_by_name=True,
    )

    sub: UUID
    username: str
    roles: str
    nombre: str
    sucursal_id: Optional[int] = None
    sucursal: Optional[str] = None
    iat: int
    exp: int
