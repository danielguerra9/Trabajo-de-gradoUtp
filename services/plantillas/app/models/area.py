from sqlalchemy import Table, Column, Integer, String, ForeignKey, UniqueConstraint, Identity
from app.database import metadata

# Un área (Cajas, Carnes...) pertenece a una plantilla.
areas = Table(
    "areas",
    metadata,
    Column("id", Integer, Identity(start=1, increment=1), primary_key=True),
    Column("plantilla_id", Integer, ForeignKey("plantillas.id", ondelete="CASCADE"), nullable=False),
    Column("nombre", String(80), nullable=False),
    UniqueConstraint("plantilla_id", "nombre", name="uq_areas_plantilla_nombre"),
)
