"""Datos iniciales: la plantilla "Excelencia operativa" con sus áreas y preguntas (solo si la base está vacía)."""
from uuid import UUID

from sqlalchemy import func, insert, select

from app.database import database
from app.models import areas, asignaciones, plantillas, preguntas

# Ids fijos de los usuarios "encargado" y "carlos" creados por el servicio de usuarios.
ENCARGADOS = [UUID("00000000-0000-0000-0000-000000000002"), UUID("00000000-0000-0000-0000-000000000003")]

AREAS = {
    "Cajas": ["¿Las áreas están limpias?", "¿El cajero usa uniforme y gafete?", "¿Hay bolsas disponibles?"],
    "Carnes": ["¿La vitrina tiene buena temperatura?", "¿Los productos tienen fecha y precio?",
               "¿El personal usa guantes y gorro?"],
    "Mercancía general": ["¿Los pasillos están despejados?", "¿Los estantes están ordenados?",
                          "¿Los precios están visibles?"],
}


async def cargar_datos_iniciales():
    if await database.fetch_val(select(func.count()).select_from(plantillas)) > 0:
        return
    plantilla_id = await database.fetch_val(insert(plantillas).values(
        nombre="Excelencia operativa",
        descripcion="Lista de verificación de las áreas de la sucursal",
    ).returning(plantillas.c.id))
    for nombre, lista in AREAS.items():
        area_id = await database.fetch_val(
            insert(areas).values(plantilla_id=plantilla_id, nombre=nombre).returning(areas.c.id))
        await database.execute_many(insert(preguntas), [{"area_id": area_id, "descripcion": d} for d in lista])
    await database.execute_many(
        insert(asignaciones), [{"plantilla_id": plantilla_id, "usuario_id": u} for u in ENCARGADOS])
