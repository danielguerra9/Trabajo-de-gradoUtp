import asyncio

from databases import Database
from decouple import config
from sqlalchemy import MetaData, URL
from sqlalchemy.dialects import postgresql
from sqlalchemy.schema import CreateTable

DATABASE_URL = URL.create(
    "postgresql+asyncpg",
    username=config("DATABASE_USER"),
    password=config("DATABASE_PASSWORD"),
    host=config("DATABASE_HOST"),
    port=config("DATABASE_PORT", cast=int),
    database=config("DATABASE_NAME")
)

if DATABASE_URL.database != "db_evaluaciones":
    raise ValueError("DEBE ESTAR CONECTADA A LA BASE DE DATOS db_evaluaciones")

if not DATABASE_URL.password:
    raise ValueError("Configure el password ")

database = Database(DATABASE_URL.render_as_string(hide_password=False))
metadata = MetaData()


async def conectar(reintentos: int = 30):
    """Conecta con la base de datos; reintenta mientras PostgreSQL termina de arrancar."""
    for intento in range(reintentos):
        try:
            await database.connect()
            return
        except Exception:
            print(f"Esperando la base de datos ({intento + 1}/{reintentos})")
            await asyncio.sleep(2)
    raise RuntimeError("No fue posible conectar con la base de datos")


async def crear_tablas():
    """Crea las tablas definidas en app/models si todavía no existen."""
    for tabla in metadata.sorted_tables:
        ddl = CreateTable(tabla, if_not_exists=True).compile(dialect=postgresql.dialect())
        await database.execute(str(ddl))
