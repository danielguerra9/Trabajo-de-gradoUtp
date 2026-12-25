from ipaddress import ip_address

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import func, insert, select, update

from app.consultas import consulta_usuarios, usuario_respuesta
from app.database import database
from app.models import auditoria_autenticacion, usuarios
from app.schemas.auth import LoginRequest
from app.schemas.token import TokenClaims, TokenResponse
from app.schemas.usuario import UsuarioResponse
from app.security.password import verificar_password
from app.security.token import crear_token, usuario_actual

router = APIRouter(prefix="/api/auth", tags=["Autenticación"])
MAX_INTENTOS = 5


async def auditar(request: Request, usuario_id, exitoso: bool):
    """Registra cada intento de inicio de sesión."""
    try:
        ip = ip_address(request.headers.get("x-real-ip") or request.client.host)
    except (ValueError, AttributeError):
        ip = None
    await database.execute(insert(auditoria_autenticacion).values(
        usuario_id=usuario_id, evento="login", exitoso=exitoso, ip=ip,
        user_agent=request.headers.get("user-agent"),
    ))


@router.post("/login", response_model=TokenResponse)
async def login(datos: LoginRequest, request: Request):
    fila = await database.fetch_one(consulta_usuarios().where(usuarios.c.username == datos.username))
    if fila is None:
        await auditar(request, None, False)
        raise HTTPException(401, "Usuario o contraseña incorrectos")
    if fila["bloqueado"]:
        await auditar(request, fila["id"], False)
        raise HTTPException(403, "Usuario bloqueado por intentos fallidos. Contacte al administrador")
    if not fila["activo"]:
        await auditar(request, fila["id"], False)
        raise HTTPException(403, "El usuario está desactivado")

    clave = await database.fetch_val(select(usuarios.c.password_hash).where(usuarios.c.id == fila["id"]))
    if not verificar_password(datos.password.get_secret_value(), clave):
        intentos = await database.fetch_val(
            update(usuarios).where(usuarios.c.id == fila["id"])
            .values(intentos_fallidos=usuarios.c.intentos_fallidos + 1)
            .returning(usuarios.c.intentos_fallidos)
        )
        if intentos >= MAX_INTENTOS:
            await database.execute(update(usuarios).where(usuarios.c.id == fila["id"]).values(bloqueado=True))
        await auditar(request, fila["id"], False)
        raise HTTPException(401, "Usuario o contraseña incorrectos")

    await database.execute(update(usuarios).where(usuarios.c.id == fila["id"])
                           .values(intentos_fallidos=0, ultimo_login=func.now()))
    await auditar(request, fila["id"], True)
    token = crear_token({
        "sub": str(fila["id"]), "username": fila["username"], "roles": fila["rol"],
        "nombre": fila["nombre"], "sucursal_id": fila["sucursal_id"], "sucursal": fila["sucursal"],
    })
    return TokenResponse(access_token=token)


@router.get("/me", response_model=UsuarioResponse)
async def me(claims: TokenClaims = Depends(usuario_actual)):
    fila = await database.fetch_one(consulta_usuarios().where(usuarios.c.id == claims.sub))
    if fila is None or not fila["activo"] or fila["bloqueado"]:
        raise HTTPException(401, "Usuario no disponible")
    return usuario_respuesta(fila)
