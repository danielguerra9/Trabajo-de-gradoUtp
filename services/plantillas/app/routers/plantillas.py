from fastapi import APIRouter, Depends
from sqlalchemy import delete, insert, select, update

from app.consultas import consulta_plantillas, plantilla_completa
from app.database import database
from app.models import asignaciones, plantillas
from app.schemas.plantilla import AsignacionUpdate, PlantillaCreate, PlantillaUpdate
from app.schemas.token import TokenClaims
from app.security.token import solo_admin, usuario_actual

router = APIRouter(prefix="/api/plantillas", tags=["Plantillas"])


@router.get("")
async def listar_plantillas(claims: TokenClaims = Depends(usuario_actual)):
    consulta = consulta_plantillas().order_by(plantillas.c.nombre)
    if claims.roles != "administrador":  # el encargado solo ve las activas que tiene asignadas
        asignadas = select(asignaciones.c.plantilla_id).where(asignaciones.c.usuario_id == claims.sub)
        consulta = consulta.where(plantillas.c.estado == "activa", plantillas.c.id.in_(asignadas))
    return [dict(f._mapping) for f in await database.fetch_all(consulta)]


@router.get("/{plantilla_id}")
async def obtener_plantilla(plantilla_id: int, claims: TokenClaims = Depends(usuario_actual)):
    return await plantilla_completa(plantilla_id, claims)


@router.post("", status_code=201)
async def crear_plantilla(datos: PlantillaCreate, claims: TokenClaims = Depends(solo_admin)):
    plantilla_id = await database.fetch_val(
        insert(plantillas).values(nombre=datos.nombre, descripcion=datos.descripcion).returning(plantillas.c.id))
    return await plantilla_completa(plantilla_id, claims)


@router.put("/{plantilla_id}")
async def editar_plantilla(plantilla_id: int, datos: PlantillaUpdate, claims: TokenClaims = Depends(solo_admin)):
    await plantilla_completa(plantilla_id, claims)
    await database.execute(update(plantillas).where(plantillas.c.id == plantilla_id).values(**datos.model_dump()))
    return await plantilla_completa(plantilla_id, claims)


@router.put("/{plantilla_id}/usuarios")
async def asignar_usuarios(plantilla_id: int, datos: AsignacionUpdate, claims: TokenClaims = Depends(solo_admin)):
    """Define qué usuarios pueden realizar la plantilla."""
    await plantilla_completa(plantilla_id, claims)
    async with database.transaction():
        await database.execute(delete(asignaciones).where(asignaciones.c.plantilla_id == plantilla_id))
        if datos.usuarios:
            await database.execute_many(insert(asignaciones), [
                {"plantilla_id": plantilla_id, "usuario_id": u} for u in set(datos.usuarios)])
    return await plantilla_completa(plantilla_id, claims)
