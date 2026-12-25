"""Reglas de negocio de las evaluaciones."""
from datetime import datetime
from zoneinfo import ZoneInfo

from decouple import config

ZONA = ZoneInfo(config("APP_TZ", default="America/Panama"))


def ahora() -> datetime:
    return datetime.now(ZONA)


def a_local(fecha):
    """Fecha en la zona horaria de la aplicación, en formato ISO."""
    return fecha.astimezone(ZONA).isoformat() if fecha else None


def nivel_de(resultado: float) -> str:
    """Nivel de excelencia operativa según el porcentaje de cumplimiento (RN-08)."""
    if resultado >= 90:
        return "Excelente"
    if resultado >= 75:
        return "Bueno"
    if resultado >= 60:
        return "Regular"
    return "Deficiente"
