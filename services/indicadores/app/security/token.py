import jwt
from decouple import config
from fastapi import Depends, Header, HTTPException
from pydantic import ValidationError

from app.schemas.token import TokenClaims

JWT_SECRET = config("JWT_SECRET")


def usuario_actual(authorization: str = Header(None)) -> TokenClaims:
    """Valida el token del encabezado Authorization (RN-01)."""
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(401, "No autenticado")
    try:
        return TokenClaims(**jwt.decode(authorization[7:], JWT_SECRET, algorithms=["HS256"]))
    except (jwt.PyJWTError, ValidationError):
        raise HTTPException(401, "Sesión inválida o expirada")


def solo_admin(claims: TokenClaims = Depends(usuario_actual)) -> TokenClaims:
    """Funciones reservadas al administrador (RN-02, RN-03)."""
    if claims.roles != "administrador":
        raise HTTPException(403, "Solo el administrador puede realizar esta acción")
    return claims


def token_de(authorization: str = Header(None)) -> str:
    """Encabezado Authorization completo, para reenviarlo a otro microservicio."""
    if not authorization:
        raise HTTPException(401, "No autenticado")
    return authorization
