from sqlalchemy import Table, Column, Integer, String, Boolean, SmallInteger, ForeignKey, DateTime, text
from sqlalchemy.dialects.postgresql import UUID
from app.database import metadata

usuarios = Table(
    "usuarios",
    metadata,
    Column("id", UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")),
    Column("username", String(50), nullable=False, unique=True),
    Column("nombre", String(100), nullable=False),
    Column("email", String(150), nullable=False, unique=True),
    Column("password_hash", String(255), nullable=False),
    Column("sucursal_id", Integer, ForeignKey("sucursales.id"), nullable=True),
    Column("activo", Boolean, nullable=False, server_default=text("true")),
    Column("bloqueado", Boolean, nullable=False, server_default=text("false")),
    Column("intentos_fallidos", SmallInteger, nullable=False, server_default=text("0")),
    Column("ultimo_login", DateTime(timezone=True), nullable=True),
    Column("creado_en", DateTime(timezone=True), nullable=False, server_default=text("CURRENT_TIMESTAMP")),
    Column("actualizado_en", DateTime(timezone=True), nullable=False, server_default=text("CURRENT_TIMESTAMP")),
)
