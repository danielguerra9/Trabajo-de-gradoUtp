from sqlalchemy import Table, Column, Integer, String, ForeignKey, DateTime, Boolean, Identity, text
from sqlalchemy.dialects.postgresql import UUID
from app.database import metadata

roles = Table(
    "roles",
    metadata,
    Column("id", Integer, Identity(start=1, increment=1), primary_key=True),
    Column("nombre", String(50), nullable=False, unique=True),
    Column("descripcion", String(255), nullable=True),
    Column("activo", Boolean, nullable=False, server_default=text("true")),
)

usuarios_roles = Table(
    "usuarios_roles",
    metadata,
    Column("usuario_id", UUID(as_uuid=True), ForeignKey("usuarios.id", ondelete="CASCADE"), primary_key=True),
    Column("rol_id", Integer, ForeignKey("roles.id", ondelete="RESTRICT"), primary_key=True),
    Column("asignado_en", DateTime(timezone=True), nullable=False, server_default=text("CURRENT_TIMESTAMP")),
)
