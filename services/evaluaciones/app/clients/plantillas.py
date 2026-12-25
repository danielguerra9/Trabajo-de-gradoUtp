import httpx
from decouple import config
from fastapi import HTTPException

PLANTILLAS_URL = config("PLANTILLAS_URL", default="http://plantillas:8000")


async def obtener_plantilla(plantilla_id: int, authorization: str) -> dict:
    """Consulta una plantilla al microservicio de Plantillas (REST)."""
    try:
        async with httpx.AsyncClient(timeout=5) as cliente:
            resp = await cliente.get(f"{PLANTILLAS_URL}/api/plantillas/{plantilla_id}",
                                     headers={"Authorization": authorization})
    except httpx.HTTPError:
        raise HTTPException(503, "El servicio de plantillas no está disponible")
    if resp.status_code == 403:
        raise HTTPException(403, "La plantilla no está asignada a su usuario")
    if resp.status_code == 404:
        raise HTTPException(404, "La plantilla no existe")
    if resp.status_code != 200:
        raise HTTPException(502, "No se pudo obtener la plantilla")
    return resp.json()
