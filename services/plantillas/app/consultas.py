from fastapi import HTTPException
from sqlalchemy import distinct, func, select, update

from app.database import database
from app.models import areas, asignaciones, plantillas, preguntas
from app.schemas.token import TokenClaims


def consulta_plantillas():
    """SELECT de plantillas con la cantidad de áreas, preguntas y usuarios asignados."""
    union = (
        plantillas.outerjoin(areas, areas.c.plantilla_id == plantillas.c.id)
        .outerjoin(preguntas, preguntas.c.area_id == areas.c.id)
        .outerjoin(asignaciones, asignaciones.c.plantilla_id == plantillas.c.id)
    )
    return (
        select(
            plantillas.c.id, plantillas.c.nombre, plantillas.c.descripcion, plantillas.c.version,
            plantillas.c.estado,
            func.count(distinct(areas.c.id)).label("num_areas"),
            func.count(distinct(preguntas.c.id)).label("num_preguntas"),
            func.count(distinct(asignaciones.c.usuario_id)).label("num_usuarios"),
        )
        .select_from(union)
        .group_by(plantillas.c.id)
    )


async def plantilla_completa(plantilla_id: int, claims: TokenClaims) -> dict:
    """Plantilla con sus áreas y preguntas. El encargado solo accede a las que tiene asignadas."""
    fila = await database.fetch_one(consulta_plantillas().where(plantillas.c.id == plantilla_id))
    if fila is None:
        raise HTTPException(404, "Plantilla no encontrada")
    es_admin = claims.roles == "administrador"
    if not es_admin:
        asignada = await database.fetch_val(select(asignaciones.c.usuario_id).where(
            asignaciones.c.plantilla_id == plantilla_id, asignaciones.c.usuario_id == claims.sub))
        if asignada is None or fila["estado"] != "activa":
            raise HTTPException(403, "La plantilla no está disponible para su usuario")
    datos = dict(fila._mapping)
    lista_areas = await database.fetch_all(
        select(areas).where(areas.c.plantilla_id == plantilla_id).order_by(areas.c.id))
    lista_preguntas = await database.fetch_all(
        select(preguntas).where(preguntas.c.area_id.in_([a["id"] for a in lista_areas])).order_by(preguntas.c.id))
    datos["areas"] = [
        {"id": a["id"], "nombre": a["nombre"],
         "preguntas": [{"id": p["id"], "descripcion": p["descripcion"]} for p in lista_preguntas
                       if p["area_id"] == a["id"]]}
        for a in lista_areas
    ]
    if es_admin:
        usuarios = await database.fetch_all(
            select(asignaciones.c.usuario_id).where(asignaciones.c.plantilla_id == plantilla_id))
        datos["asignados"] = [str(u["usuario_id"]) for u in usuarios]
    return datos


async def subir_version(plantilla_id: int):
    """Cada cambio en las áreas o preguntas sube la versión de la plantilla (RN-12)."""
    await database.execute(
        update(plantillas).where(plantillas.c.id == plantilla_id).values(version=plantillas.c.version + 1))
