"""App Ignite - Microservicio de Indicadores (RF-13, RF-14).

No tiene base de datos propia: consulta a Evaluaciones y calcula en el momento (RN-11).
"""
from fastapi import FastAPI

from app.routers import indicadores

app = FastAPI(
    title="App Ignite - Indicadores",
    docs_url="/docs/indicadores",
    openapi_url="/docs/indicadores/openapi.json",
)
app.include_router(indicadores.router)


@app.get("/health")
def health():
    return {"servicio": "indicadores", "estado": "ok"}
