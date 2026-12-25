from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import case, distinct, func, insert, literal_column, select, update

from app.clients.plantillas import obtener_plantilla
from app.consultas import consulta_evaluaciones, evaluacion_con_respuestas, evaluacion_respuesta, filtrar
from app.database import database
from app.models import evaluaciones, respuestas
from app.reglas import ahora, nivel_de
from app.schemas.evaluacion import EvaluacionCreate, RespuestaUpdate
from app.schemas.token import TokenClaims
from app.security.token import token_de, usuario_actual

router = APIRouter(prefix="/api/evaluaciones", tags=["Evaluaciones"])


# RF-07: iniciar una evaluación con una plantilla asignada al usuario
@router.post("", status_code=201)
async def iniciar_evaluacion(datos: EvaluacionCreate, claims: TokenClaims = Depends(usuario_actual),
                             auth: str = Depends(token_de)):
    if claims.roles != "encargado":
        raise HTTPException(403, "Solo el encargado realiza evaluaciones")
    if not claims.sucursal_id:
        raise HTTPException(422, "Su usuario no tiene sucursal asignada")
    plantilla = await obtener_plantilla(datos.plantilla_id, auth)
    preguntas = [(a["nombre"], p) for a in plantilla["areas"] for p in a["preguntas"]]
    if not preguntas:
        raise HTTPException(409, "La plantilla no tiene preguntas")
    async with database.transaction():
        evaluacion_id = await database.fetch_val(insert(evaluaciones).values(
            plantilla_id=plantilla["id"], plantilla_nombre=plantilla["nombre"],
            plantilla_version=plantilla["version"], usuario_id=claims.sub, usuario_nombre=claims.nombre,
            sucursal_id=claims.sucursal_id, sucursal_nombre=claims.sucursal, fecha_inicio=ahora(),
        ).returning(evaluaciones.c.id))
        await database.execute_many(insert(respuestas), [
            {"evaluacion_id": evaluacion_id, "pregunta_id": p["id"], "orden": orden,
             "area_nombre": area, "descripcion": p["descripcion"]}
            for orden, (area, p) in enumerate(preguntas, start=1)
        ])
    return await evaluacion_con_respuestas(evaluacion_id, claims)


# RF-08: registrar las respuestas (Sí / No)
@router.put("/{evaluacion_id}/respuestas/{pregunta_id}")
async def registrar_respuesta(evaluacion_id: int, pregunta_id: int, datos: RespuestaUpdate,
                              claims: TokenClaims = Depends(usuario_actual)):
    evaluacion = await evaluacion_con_respuestas(evaluacion_id, claims)
    if evaluacion["estado"] == "finalizada":  # RN-09
        raise HTTPException(409, "La evaluación ya fue finalizada y no puede modificarse")
    if claims.roles != "encargado":
        raise HTTPException(403, "Solo el encargado registra respuestas")
    actualizada = await database.fetch_val(
        update(respuestas)
        .where(respuestas.c.evaluacion_id == evaluacion_id, respuestas.c.pregunta_id == pregunta_id)
        .values(respuesta=datos.respuesta, observacion=datos.observacion)
        .returning(respuestas.c.id))
    if actualizada is None:
        raise HTTPException(404, "La pregunta no pertenece a esta evaluación")
    return {"pregunta_id": pregunta_id, "respuesta": datos.respuesta, "observacion": datos.observacion}


# RF-09 y RF-10: finalizar, calcular y guardar el resultado
@router.post("/{evaluacion_id}/finalizar")
async def finalizar_evaluacion(evaluacion_id: int, claims: TokenClaims = Depends(usuario_actual)):
    evaluacion = await evaluacion_con_respuestas(evaluacion_id, claims)
    if claims.roles != "encargado":
        raise HTTPException(403, "Solo el encargado finaliza evaluaciones")
    if evaluacion["estado"] == "finalizada":
        raise HTTPException(409, "La evaluación ya fue finalizada")
    lista = evaluacion["respuestas"]
    pendientes = [r for r in lista if not r["respuesta"]]
    if pendientes:
        raise HTTPException(422, f"Faltan {len(pendientes)} pregunta(s) por responder")
    resultado = round(sum(1 for r in lista if r["respuesta"] == "si") / len(lista) * 100, 2)  # RN-08
    await database.execute(update(evaluaciones).where(evaluaciones.c.id == evaluacion_id).values(
        resultado=resultado, nivel=nivel_de(resultado), fecha_fin=ahora(), estado="finalizada"))
    return await evaluacion_con_respuestas(evaluacion_id, claims)


# RF-11 y RF-12: historial con filtros
@router.get("")
async def listar_evaluaciones(fecha_desde: Optional[date] = None, fecha_hasta: Optional[date] = None,
                              sucursal_id: Optional[int] = None, estado: Optional[str] = None,
                              limite: int = 500, claims: TokenClaims = Depends(usuario_actual)):
    consulta = filtrar(consulta_evaluaciones(), fecha_desde, fecha_hasta, sucursal_id)
    consulta = consulta.order_by(evaluaciones.c.fecha_inicio.desc()).limit(limite)
    if claims.roles != "administrador":  # el encargado solo ve las suyas
        consulta = consulta.where(evaluaciones.c.usuario_id == claims.sub)
    if estado:
        consulta = consulta.where(evaluaciones.c.estado == estado)
    return [evaluacion_respuesta(f) for f in await database.fetch_all(consulta)]


# Cumplimiento por área (lo usa el servicio de indicadores)
@router.get("/por-area")
async def cumplimiento_por_area(fecha_desde: Optional[date] = None, fecha_hasta: Optional[date] = None,
                                sucursal_id: Optional[int] = None, claims: TokenClaims = Depends(usuario_actual)):
    if claims.roles != "administrador":
        raise HTTPException(403, "Solo el administrador consulta los indicadores")
    cumple = case((respuestas.c.respuesta == "si", literal_column("100.0")), else_=literal_column("0.0"))
    consulta = (
        select(respuestas.c.area_nombre.label("nombre"),
               func.count(distinct(respuestas.c.evaluacion_id)).label("evaluaciones"),
               func.avg(cumple).label("cumplimiento"))
        .select_from(respuestas.join(evaluaciones, evaluaciones.c.id == respuestas.c.evaluacion_id))
        .where(evaluaciones.c.estado == "finalizada")
        .group_by(respuestas.c.area_nombre).order_by(respuestas.c.area_nombre)
    )
    filas = await database.fetch_all(filtrar(consulta, fecha_desde, fecha_hasta, sucursal_id))
    return [{"nombre": f["nombre"], "evaluaciones": f["evaluaciones"],
             "cumplimiento": round(float(f["cumplimiento"]), 2)} for f in filas]


# RF-15: trazabilidad (detalle completo)
@router.get("/{evaluacion_id}")
async def obtener_evaluacion(evaluacion_id: int, claims: TokenClaims = Depends(usuario_actual)):
    return await evaluacion_con_respuestas(evaluacion_id, claims)
