"""App Ignite - Microservicio de Usuarios (RF-01, RF-02)."""
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import models  # noqa: F401  (registra las tablas)
from app.database import conectar, crear_tablas, database
from app.routers import auth, sucursales, usuarios
from app.seed import cargar_datos_iniciales


@asynccontextmanager
async def lifespan(_: FastAPI):
    await conectar()
    await crear_tablas()
    await cargar_datos_iniciales()
    yield
    await database.disconnect()


app = FastAPI(
    title="App Ignite - Usuarios",
    docs_url="/docs/usuarios",
    openapi_url="/docs/usuarios/openapi.json",
    lifespan=lifespan,
)
app.include_router(auth.router)
app.include_router(usuarios.router)
app.include_router(sucursales.router)


@app.get("/health")
def health():
    return {"servicio": "usuarios", "estado": "ok"}
