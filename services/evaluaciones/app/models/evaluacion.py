from sqlalchemy import Table, Column, Integer, String, Float, DateTime, CheckConstraint, Identity, text
from sqlalchemy.dialects.postgresql import UUID
from app.database import metadata

# Se guarda el id y el nombre (copia histórica) de plantilla, usuario y sucursal:
# una evaluación finalizada no cambia aunque esos datos se modifiquen después (RN-12).
evaluaciones = Table(
    "evaluaciones",
    metadata,
    Column("id", Integer, Identity(start=1, increment=1), primary_key=True),
    Column("plantilla_id", Integer, nullable=False),
    Column("plantilla_nombre", String(120), nullable=False),
    Column("plantilla_version", Integer, nullable=False),
    Column("usuario_id", UUID(as_uuid=True), nullable=False),
    Column("usuario_nombre", String(100), nullable=False),
    Column("sucursal_id", Integer, nullable=False),
    Column("sucursal_nombre", String(80), nullable=False),
    Column("fecha_inicio", DateTime(timezone=True), nullable=False),
    Column("fecha_fin", DateTime(timezone=True), nullable=True),
    Column("resultado", Float, nullable=True),
    Column("nivel", String(20), nullable=True),
    Column("estado", String(15), nullable=False, server_default=text("'en_progreso'")),
    CheckConstraint("estado IN ('en_progreso', 'finalizada')", name="ck_evaluaciones_estado"),
)
