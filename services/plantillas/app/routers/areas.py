from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import delete, insert, select, update

from app.consultas import plantilla_completa, subir_version
from app.database import database
from app.models import areas, preguntas
from app.schemas.area import AreaCreate
from app.schemas.pregunta import PreguntaCreate
from app.schemas.token import TokenClaims
from app.security.token import solo_admin

router = APIRouter(prefix="/api", tags=["Áreas"])


async def plantilla_de_area(area_id: int) -> int:
    plantilla_id = await database.fetch_val(select(areas.c.plantilla_id).where(areas.c.id == area_id))
    if plantilla_id is None:
        raise HTTPException(404, "Área no encontrada")
    return plantilla_id


async def validar_nombre(plantilla_id: int, nombre: str, excepto: int = 0):
    existe = await database.fetch_val(select(areas.c.id).where(
        areas.c.plantilla_id == plantilla_id, areas.c.nombre == nombre, areas.c.id != excepto))
    if existe:
        raise HTTPException(409, "La plantilla ya tiene un área con ese nombre")


@router.post("/plantillas/{plantilla_id}/areas", status_code=201)
async def agregar_area(plantilla_id: int, datos: AreaCreate, claims: TokenClaims = Depends(solo_admin)):
    await plantilla_completa(plantilla_id, claims)
    await validar_nombre(plantilla_id, datos.nombre)
    async with database.transaction():
        await database.execute(insert(areas).values(plantilla_id=plantilla_id, nombre=datos.nombre))
        await subir_version(plantilla_id)
    return await plantilla_completa(plantilla_id, claims)


@router.put("/areas/{area_id}")
async def modificar_area(area_id: int, datos: AreaCreate, claims: TokenClaims = Depends(solo_admin)):
    plantilla_id = await plantilla_de_area(area_id)
    await validar_nombre(plantilla_id, datos.nombre, area_id)
    async with database.transaction():
        await database.execute(update(areas).where(areas.c.id == area_id).values(nombre=datos.nombre))
        await subir_version(plantilla_id)
    return await plantilla_completa(plantilla_id, claims)


@router.delete("/areas/{area_id}")
async def eliminar_area(area_id: int, claims: TokenClaims = Depends(solo_admin)):
    plantilla_id = await plantilla_de_area(area_id)
    async with database.transaction():
        await database.execute(delete(areas).where(areas.c.id == area_id))
        await subir_version(plantilla_id)
    return await plantilla_completa(plantilla_id, claims)


@router.post("/areas/{area_id}/preguntas", status_code=201)
async def agregar_pregunta(area_id: int, datos: PreguntaCreate, claims: TokenClaims = Depends(solo_admin)):
    plantilla_id = await plantilla_de_area(area_id)
    async with database.transaction():
        await database.execute(insert(preguntas).values(area_id=area_id, descripcion=datos.descripcion))
        await subir_version(plantilla_id)
    return await plantilla_completa(plantilla_id, claims)
