from sqlalchemy import select
from app.models import roles, sucursales, usuarios, usuarios_roles


def consulta_usuarios():
    """SELECT de usuarios junto con su rol y su sucursal."""
    union = (
        usuarios.outerjoin(sucursales, usuarios.c.sucursal_id == sucursales.c.id)
        .outerjoin(usuarios_roles, usuarios_roles.c.usuario_id == usuarios.c.id)
        .outerjoin(roles, roles.c.id == usuarios_roles.c.rol_id)
    )
    return select(
        usuarios.c.id, usuarios.c.username, usuarios.c.nombre, usuarios.c.email,
        usuarios.c.activo, usuarios.c.bloqueado, usuarios.c.sucursal_id,
        sucursales.c.nombre.label("sucursal"), roles.c.nombre.label("rol"),
    ).select_from(union)


def usuario_respuesta(fila) -> dict:
    datos = dict(fila._mapping)
    datos["estado"] = "bloqueado" if datos["bloqueado"] else ("activo" if datos["activo"] else "inactivo")
    return datos
