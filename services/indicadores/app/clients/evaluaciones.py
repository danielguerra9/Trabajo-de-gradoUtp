from datetime import date
from typing import Optional

import httpx
from decouple import config
from fastapi import HTTPException

EVALUACIONES_URL = config("EVALUACIONES_URL", default="http://evaluaciones:8000")


async def consultar(ruta: str, authorization: str, params: dict) -> list:
    """GET al microservicio de Evaluaciones (REST)."""
    params = {k: v for k, v in params.items() if v is not None}
    try:
        async with httpx.AsyncClient(timeout=10) as cliente:
            resp = await cliente.get(f"{EVALUACIONES_URL}{ruta}", params=params,
                                     headers={"Authorization": authorization})
    except httpx.HTTPError:
        raise HTTPException(503, "El servicio de evaluaciones no está disponible")
    if resp.status_code != 200:
        raise HTTPException(502, "No se pudieron obtener las evaluaciones")
    return resp.json()


async def evaluaciones_finalizadas(authorization: str, fecha_desde: Optional[date], fecha_hasta: Optional[date],
                                   sucursal_id: Optional[int]) -> list:
    return await consultar("/api/evaluaciones", authorization, {
        "estado": "finalizada", "limite": 5000, "fecha_desde": fecha_desde, "fecha_hasta": fecha_hasta,
        "sucursal_id": sucursal_id})


async def cumplimiento_por_area(authorization: str, fecha_desde: Optional[date], fecha_hasta: Optional[date],
                                sucursal_id: Optional[int]) -> list:
    return await consultar("/api/evaluaciones/por-area", authorization, {
        "fecha_desde": fecha_desde, "fecha_hasta": fecha_hasta, "sucursal_id": sucursal_id})
