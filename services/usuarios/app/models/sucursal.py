from sqlalchemy import Table, Column, Integer, String, Identity, text
from app.database import metadata

sucursales = Table(
    "sucursales",
    metadata,
    Column("id", Integer, Identity(start=1, increment=1), primary_key=True),
    Column("nombre", String(80), nullable=False, unique=True),
    Column("ubicacion", String(150), nullable=True),
    Column("estado", String(10), nullable=False, server_default=text("'activa'")),
)
