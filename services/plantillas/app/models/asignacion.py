from sqlalchemy import Table, Column, Integer, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from app.database import metadata

# Qué usuarios pueden realizar cada plantilla (el id viene del servicio de usuarios).
asignaciones = Table(
    "asignaciones",
    metadata,
    Column("plantilla_id", Integer, ForeignKey("plantillas.id", ondelete="CASCADE"), primary_key=True),
    Column("usuario_id", UUID(as_uuid=True), primary_key=True),
)
