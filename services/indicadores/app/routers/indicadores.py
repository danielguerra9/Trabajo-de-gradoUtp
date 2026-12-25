from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends

from app.calculos import agrupar, promedio, tendencia_diaria
from app.clients.evaluaciones import cumplimiento_por_area, evaluaciones_finalizadas
from app.schemas.token import TokenClaims
from app.security.token import solo_admin, token_de

router = APIRouter(prefix="/api/indicadores", tags=["Indicadores"])


def filtros(fecha_desde: Optional[date] = None, fecha_hasta: Optional[date] = None,
            sucursal_id: Optional[int] = None):
    return fecha_desde, fecha_hasta, sucursal_id


@router.get("/resumen")
async def resumen(f=Depends(filtros), _: TokenClaims = Depends(solo_admin), auth: str = Depends(token_de)):
    """Total, cumplimiento promedio, niveles, mejor área y área a mejorar."""
    evaluaciones = await evaluaciones_finalizadas(auth, *f)
    por_area = await cumplimiento_por_area(auth, *f)
    niveles = {"Excelente": 0, "Bueno": 0, "Regular": 0, "Deficiente": 0}
    for e in evaluaciones:
        niveles[e["nivel"]] += 1
    return {
        "total_evaluaciones": len(evaluaciones),
        "cumplimiento_promedio": promedio([e["resultado"] for e in evaluaciones]),
        "niveles": niveles,
        "mejor_area": max(por_area, key=lambda a: a["cumplimiento"]) if por_area else None,
        "area_a_mejorar": min(por_area, key=lambda a: a["cumplimiento"]) if por_area else None,
    }


@router.get("/por-area")
async def por_area(f=Depends(filtros), _: TokenClaims = Depends(solo_admin), auth: str = Depends(token_de)):
    return await cumplimiento_por_area(auth, *f)


@router.get("/por-sucursal")
async def por_sucursal(f=Depends(filtros), _: TokenClaims = Depends(solo_admin), auth: str = Depends(token_de)):
    return agrupar(await evaluaciones_finalizadas(auth, *f), "sucursal")


@router.get("/tendencia")
async def tendencia(f=Depends(filtros), _: TokenClaims = Depends(solo_admin), auth: str = Depends(token_de)):
    """Cumplimiento promedio por día."""
    return tendencia_diaria(await evaluaciones_finalizadas(auth, *f))
