from sqlalchemy import Table, Column, Integer, String, Boolean, ForeignKey, DateTime, Text, text
from sqlalchemy.dialects.postgresql import UUID, INET
from app.database import metadata

auditoria_autenticacion = Table(
    "auditoria_autenticacion",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("usuario_id", UUID(as_uuid=True), ForeignKey("usuarios.id", ondelete="SET NULL")),
    Column("evento", String(50), nullable=False),
    Column("exitoso", Boolean, nullable=False),
    Column("ip", INET, nullable=True),
    Column("user_agent", Text, nullable=True),
    Column("fecha", DateTime(timezone=True), nullable=False, server_default=text("CURRENT_TIMESTAMP")),
)
