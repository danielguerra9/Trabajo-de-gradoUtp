"""Datos iniciales: roles, sucursales y usuarios de prueba (solo si la base está vacía)."""
from uuid import UUID

from sqlalchemy import func, insert, select

from app.database import database
from app.models import roles, sucursales, usuarios, usuarios_roles
from app.security.password import hash_password

# El id es fijo para que el servicio de plantillas pueda asignarles la plantilla inicial.
USUARIOS = [
    ("00000000-0000-0000-0000-000000000001", "admin", "Daniel Guerra", "admin@ignite.com", "Admin123", "administrador", None),
    ("00000000-0000-0000-0000-000000000002", "encargado", "María Pérez", "encargado@ignite.com", "Encargado123", "encargado", "Sucursal Central"),
    ("00000000-0000-0000-0000-000000000003", "carlos", "Carlos Díaz", "carlos@ignite.com", "Encargado123", "encargado", "Sucursal Norte"),
]


async def cargar_datos_iniciales():
    if await database.fetch_val(select(func.count()).select_from(roles)) > 0:
        return
    await database.execute_many(insert(roles), [
        {"nombre": "administrador", "descripcion": "Gestiona usuarios, plantillas e indicadores"},
        {"nombre": "encargado", "descripcion": "Realiza las evaluaciones de su sucursal"},
    ])
    await database.execute_many(insert(sucursales), [
        {"nombre": "Sucursal Central", "ubicacion": "Ciudad de Panamá"},
        {"nombre": "Sucursal Norte", "ubicacion": "Panamá Norte"},
        {"nombre": "Sucursal Sur", "ubicacion": "Arraiján"},
    ])
    for id_usuario, username, nombre, email, clave, rol, sucursal in USUARIOS:
        rol_id = await database.fetch_val(select(roles.c.id).where(roles.c.nombre == rol))
        sucursal_id = await database.fetch_val(select(sucursales.c.id).where(sucursales.c.nombre == sucursal))
        usuario_id = await database.fetch_val(insert(usuarios).values(
            id=UUID(id_usuario), username=username, nombre=nombre, email=email,
            password_hash=hash_password(clave), sucursal_id=sucursal_id,
        ).returning(usuarios.c.id))
        await database.execute(insert(usuarios_roles).values(usuario_id=usuario_id, rol_id=rol_id))
