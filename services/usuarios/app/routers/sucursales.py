from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import insert, select

from app.database import database
from app.models import sucursales
from app.schemas.sucursal import SucursalCreate
from app.schemas.token import TokenClaims
from app.security.token import solo_admin, usuario_actual

router = APIRouter(prefix="/api/sucursales", tags=["Sucursales"])


@router.get("")
async def listar_sucursales(_: TokenClaims = Depends(usuario_actual)):
    filas = await database.fetch_all(select(sucursales).order_by(sucursales.c.nombre))
    return [dict(f._mapping) for f in filas]


@router.post("", status_code=201)
async def crear_sucursal(datos: SucursalCreate, _: TokenClaims = Depends(solo_admin)):
    if await database.fetch_val(select(sucursales.c.id).where(sucursales.c.nombre == datos.nombre)):
        raise HTTPException(409, "Ya existe una sucursal con ese nombre")
    fila = await database.fetch_one(
        insert(sucursales).values(nombre=datos.nombre, ubicacion=datos.ubicacion).returning(sucursales))
    return dict(fila._mapping)
