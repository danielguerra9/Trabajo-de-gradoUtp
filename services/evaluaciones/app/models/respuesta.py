from sqlalchemy import Table, Column, Integer, String, ForeignKey, CheckConstraint, Identity
from app.database import metadata

# Copia de cada pregunta (con su área) al iniciar la evaluación; la respuesta es Sí o No.
respuestas = Table(
    "respuestas",
    metadata,
    Column("id", Integer, Identity(start=1, increment=1), primary_key=True),
    Column("evaluacion_id", Integer, ForeignKey("evaluaciones.id", ondelete="CASCADE"), nullable=False),
    Column("pregunta_id", Integer, nullable=False),
    Column("orden", Integer, nullable=False),
    Column("area_nombre", String(80), nullable=False),
    Column("descripcion", String(300), nullable=False),
    Column("respuesta", String(2), nullable=True),
    Column("observacion", String(300), nullable=True),
    CheckConstraint("respuesta IN ('si', 'no')", name="ck_respuestas_valor"),
)
