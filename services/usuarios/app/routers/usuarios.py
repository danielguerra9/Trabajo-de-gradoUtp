from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, insert, or_, select, update, delete

from app.consultas import consulta_usuarios, usuario_respuesta
from app.database import database
from app.models import roles, sucursales, usuarios, usuarios_roles
from app.schemas.token import TokenClaims
from app.schemas.usuario import UsuarioCreate, UsuarioResponse, UsuarioUpdate
from app.security.password import hash_password
from app.security.token import solo_admin

router = APIRouter(prefix="/api/usuarios", tags=["Usuarios"])


async def validar_rol_y_sucursal(rol: str, sucursal_id):
    """Devuelve el id del rol; el encargado debe tener una sucursal existente."""
    rol_id = await database.fetch_val(select(roles.c.id).where(roles.c.nombre == rol))
    if rol == "encargado":
        existe = sucursal_id and await database.fetch_val(select(sucursales.c.id).where(sucursales.c.id == sucursal_id))
        if not existe:
            raise HTTPException(422, "El encargado debe tener una sucursal válida")
    return rol_id


async def obtener_usuario(usuario_id: UUID) -> dict:
    fila = await database.fetch_one(consulta_usuarios().where(usuarios.c.id == usuario_id))
    if fila is None:
        raise HTTPException(404, "Usuario no encontrado")
    return usuario_respuesta(fila)


@router.get("", response_model=List[UsuarioResponse])
async def listar_usuarios(_: TokenClaims = Depends(solo_admin)):
    filas = await database.fetch_all(consulta_usuarios().order_by(usuarios.c.creado_en))
    return [usuario_respuesta(f) for f in filas]


@router.post("", status_code=201, response_model=UsuarioResponse)
async def crear_usuario(datos: UsuarioCreate, _: TokenClaims = Depends(solo_admin)):
    repetido = await database.fetch_val(select(usuarios.c.id).where(
        or_(usuarios.c.username == datos.username, usuarios.c.email == datos.email)))
    if repetido:
        raise HTTPException(409, "Ya existe un usuario con ese nombre de usuario o correo")
    rol_id = await validar_rol_y_sucursal(datos.rol, datos.sucursal_id)
    async with database.transaction():
        nuevo_id = await database.fetch_val(insert(usuarios).values(
            username=datos.username, nombre=datos.nombre, email=datos.email,
            password_hash=hash_password(datos.password.get_secret_value()),
            sucursal_id=datos.sucursal_id,
        ).returning(usuarios.c.id))
        await database.execute(insert(usuarios_roles).values(usuario_id=nuevo_id, rol_id=rol_id))
    return await obtener_usuario(nuevo_id)


@router.put("/{usuario_id}", response_model=UsuarioResponse)
async def modificar_usuario(usuario_id: UUID, datos: UsuarioUpdate, _: TokenClaims = Depends(solo_admin)):
    await obtener_usuario(usuario_id)
    repetido = await database.fetch_val(select(usuarios.c.id).where(
        usuarios.c.email == datos.email, usuarios.c.id != usuario_id))
    if repetido:
        raise HTTPException(409, "Ya existe un usuario con ese correo")
    rol_id = await validar_rol_y_sucursal(datos.rol, datos.sucursal_id)
    valores = {"nombre": datos.nombre, "email": datos.email, "sucursal_id": datos.sucursal_id,
               "actualizado_en": func.now()}
    if datos.password:
        valores["password_hash"] = hash_password(datos.password.get_secret_value())
    async with database.transaction():
        await database.execute(update(usuarios).where(usuarios.c.id == usuario_id).values(**valores))
        await database.execute(delete(usuarios_roles).where(usuarios_roles.c.usuario_id == usuario_id))
        await database.execute(insert(usuarios_roles).values(usuario_id=usuario_id, rol_id=rol_id))
    return await obtener_usuario(usuario_id)


@router.patch("/{usuario_id}/estado", response_model=UsuarioResponse)
async def cambiar_estado(usuario_id: UUID, claims: TokenClaims = Depends(solo_admin)):
    """Activa o desactiva un usuario."""
    usuario = await obtener_usuario(usuario_id)
    if usuario_id == claims.sub:
        raise HTTPException(409, "No puede desactivar su propio usuario")
    await database.execute(update(usuarios).where(usuarios.c.id == usuario_id)
                           .values(activo=not usuario["activo"], actualizado_en=func.now()))
    return await obtener_usuario(usuario_id)


@router.patch("/{usuario_id}/desbloquear", response_model=UsuarioResponse)
async def desbloquear(usuario_id: UUID, _: TokenClaims = Depends(solo_admin)):
    await obtener_usuario(usuario_id)
    await database.execute(update(usuarios).where(usuarios.c.id == usuario_id)
                           .values(bloqueado=False, intentos_fallidos=0, actualizado_en=func.now()))
    return await obtener_usuario(usuario_id)
