from collections import defaultdict


def promedio(valores: list) -> float:
    return round(sum(valores) / len(valores), 2) if valores else 0.0


def agrupar(evaluaciones: list, clave: str) -> list:
    """Cumplimiento promedio y cantidad de evaluaciones por 'area' o por 'sucursal'."""
    grupos = defaultdict(list)
    for e in evaluaciones:
        grupos[e[clave]].append(e["resultado"])
    return sorted(
        ({"nombre": k, "evaluaciones": len(v), "cumplimiento": promedio(v)} for k, v in grupos.items()),
        key=lambda g: g["nombre"],
    )


def tendencia_diaria(evaluaciones: list) -> list:
    dias = defaultdict(list)
    for e in evaluaciones:
        dias[e["fecha_inicio"][:10]].append(e["resultado"])
    return [{"fecha": d, "evaluaciones": len(v), "cumplimiento": promedio(v)} for d, v in sorted(dias.items())]
