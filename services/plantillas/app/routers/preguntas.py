from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import delete, select, update

from app.consultas import plantilla_completa, subir_version
from app.database import database
from app.models import areas, preguntas
from app.schemas.pregunta import PreguntaCreate
from app.schemas.token import TokenClaims
from app.security.token import solo_admin

router = APIRouter(prefix="/api/preguntas", tags=["Preguntas"])


async def plantilla_de(pregunta_id: int) -> int:
    union = preguntas.join(areas, areas.c.id == preguntas.c.area_id)
    plantilla_id = await database.fetch_val(
        select(areas.c.plantilla_id).select_from(union).where(preguntas.c.id == pregunta_id))
    if plantilla_id is None:
        raise HTTPException(404, "Pregunta no encontrada")
    return plantilla_id


@router.put("/{pregunta_id}")
async def modificar_pregunta(pregunta_id: int, datos: PreguntaCreate, claims: TokenClaims = Depends(solo_admin)):
    plantilla_id = await plantilla_de(pregunta_id)
    async with database.transaction():
        await database.execute(
            update(preguntas).where(preguntas.c.id == pregunta_id).values(descripcion=datos.descripcion))
        await subir_version(plantilla_id)
    return await plantilla_completa(plantilla_id, claims)


@router.delete("/{pregunta_id}")
async def eliminar_pregunta(pregunta_id: int, claims: TokenClaims = Depends(solo_admin)):
    plantilla_id = await plantilla_de(pregunta_id)
    async with database.transaction():
        await database.execute(delete(preguntas).where(preguntas.c.id == pregunta_id))
        await subir_version(plantilla_id)
    return await plantilla_completa(plantilla_id, claims)
