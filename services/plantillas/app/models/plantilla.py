from sqlalchemy import Table, Column, Integer, String, DateTime, Identity, text
from app.database import metadata

plantillas = Table(
    "plantillas",
    metadata,
    Column("id", Integer, Identity(start=1, increment=1), primary_key=True),
    Column("nombre", String(120), nullable=False),
    Column("descripcion", String(300), nullable=True),
    Column("version", Integer, nullable=False, server_default=text("1")),
    Column("estado", String(10), nullable=False, server_default=text("'activa'")),
    Column("creada_en", DateTime(timezone=True), nullable=False, server_default=text("CURRENT_TIMESTAMP")),
)
