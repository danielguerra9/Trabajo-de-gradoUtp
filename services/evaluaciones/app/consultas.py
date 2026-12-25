from datetime import datetime, time, timedelta

from fastapi import HTTPException
from sqlalchemy import select

from app.database import database
from app.models import evaluaciones, respuestas
from app.reglas import ZONA, a_local
from app.schemas.token import TokenClaims


def consulta_evaluaciones():
    return select(
        evaluaciones.c.id, evaluaciones.c.plantilla_id, evaluaciones.c.plantilla_nombre.label("plantilla"),
        evaluaciones.c.plantilla_version, evaluaciones.c.usuario_id, evaluaciones.c.usuario_nombre.label("usuario"),
        evaluaciones.c.sucursal_id, evaluaciones.c.sucursal_nombre.label("sucursal"), evaluaciones.c.fecha_inicio,
        evaluaciones.c.fecha_fin, evaluaciones.c.resultado, evaluaciones.c.nivel, evaluaciones.c.estado,
    )


def filtrar(consulta, fecha_desde, fecha_hasta, sucursal_id):
    """Filtros comunes del historial y de los indicadores."""
    if fecha_desde:
        consulta = consulta.where(evaluaciones.c.fecha_inicio >= datetime.combine(fecha_desde, time.min, ZONA))
    if fecha_hasta:
        fin = datetime.combine(fecha_hasta + timedelta(days=1), time.min, ZONA)
        consulta = consulta.where(evaluaciones.c.fecha_inicio < fin)
    if sucursal_id:
        consulta = consulta.where(evaluaciones.c.sucursal_id == sucursal_id)
    return consulta


def evaluacion_respuesta(fila) -> dict:
    datos = dict(fila._mapping)
    datos["fecha_inicio"] = a_local(datos["fecha_inicio"])
    datos["fecha_fin"] = a_local(datos["fecha_fin"])
    return datos


async def evaluacion_con_respuestas(evaluacion_id: int, claims: TokenClaims) -> dict:
    """Detalle de una evaluación. El encargado solo accede a las suyas."""
    fila = await database.fetch_one(consulta_evaluaciones().where(evaluaciones.c.id == evaluacion_id))
    if fila is None:
        raise HTTPException(404, "Evaluación no encontrada")
    if claims.roles != "administrador" and fila["usuario_id"] != claims.sub:
        raise HTTPException(403, "No tiene acceso a esta evaluación")
    datos = evaluacion_respuesta(fila)
    filas = await database.fetch_all(
        select(respuestas).where(respuestas.c.evaluacion_id == evaluacion_id).order_by(respuestas.c.orden))
    datos["respuestas"] = [
        {k: v for k, v in dict(f._mapping).items() if k not in ("id", "evaluacion_id")} for f in filas]
    datos["respondidas"] = sum(1 for r in datos["respuestas"] if r["respuesta"])
    return datos
