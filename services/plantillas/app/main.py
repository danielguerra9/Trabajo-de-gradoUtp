"""App Ignite - Microservicio de Plantillas (RF-03 a RF-06)."""
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import models  # noqa: F401  (registra las tablas)
from app.database import conectar, crear_tablas, database
from app.routers import areas, plantillas, preguntas
from app.seed import cargar_datos_iniciales


@asynccontextmanager
async def lifespan(_: FastAPI):
    await conectar()
    await crear_tablas()
    await cargar_datos_iniciales()
    yield
    await database.disconnect()


app = FastAPI(
    title="App Ignite - Plantillas",
    docs_url="/docs/plantillas",
    openapi_url="/docs/plantillas/openapi.json",
    lifespan=lifespan,
)
app.include_router(areas.router)
app.include_router(plantillas.router)
app.include_router(preguntas.router)


@app.get("/health")
def health():
    return {"servicio": "plantillas", "estado": "ok"}
