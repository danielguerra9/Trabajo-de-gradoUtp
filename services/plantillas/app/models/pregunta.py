from sqlalchemy import Table, Column, Integer, String, ForeignKey, Identity
from app.database import metadata

# Una pregunta pertenece a un área y se responde con Sí o No.
preguntas = Table(
    "preguntas",
    metadata,
    Column("id", Integer, Identity(start=1, increment=1), primary_key=True),
    Column("area_id", Integer, ForeignKey("areas.id", ondelete="CASCADE"), nullable=False),
    Column("descripcion", String(300), nullable=False),
)
