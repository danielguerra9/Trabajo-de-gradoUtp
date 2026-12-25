"""App Ignite - Microservicio de Evaluaciones (RF-07 a RF-12, RF-15)."""
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import models  # noqa: F401  (registra las tablas)
from app.database import conectar, crear_tablas, database
from app.routers import evaluaciones


@asynccontextmanager
async def lifespan(_: FastAPI):
    await conectar()
    await crear_tablas()
    yield
    await database.disconnect()


app = FastAPI(
    title="App Ignite - Evaluaciones",
    docs_url="/docs/evaluaciones",
    openapi_url="/docs/evaluaciones/openapi.json",
    lifespan=lifespan,
)
app.include_router(evaluaciones.router)


@app.get("/health")
def health():
    return {"servicio": "evaluaciones", "estado": "ok"}
