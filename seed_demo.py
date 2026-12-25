#!/usr/bin/env python3
"""Crea evaluaciones de ejemplo para que el dashboard muestre datos.

Uso (con el sistema levantado):  python3 scripts/seed_demo.py [URL_BASE]
Por defecto usa http://localhost:8080. Solo usa la biblioteca estándar de Python.
"""
import json
import random
import sys
import urllib.request

BASE = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://localhost:8080"
random.seed(7)


def llamar(ruta, metodo="GET", cuerpo=None, token=None):
    req = urllib.request.Request(
        BASE + ruta, method=metodo,
        data=json.dumps(cuerpo).encode() if cuerpo is not None else None,
        headers={"Content-Type": "application/json", **({"Authorization": f"Bearer {token}"} if token else {})},
    )
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read())


def login(username, password):
    return llamar("/api/auth/login", "POST", {"username": username, "password": password})["access_token"]


# (usuario, contraseña, probabilidad de que una pregunta cumpla)
encargados = [("encargado", "Encargado123", 0.85), ("carlos", "Encargado123", 0.65)]
creadas = 0
for username, clave, prob_cumple in encargados:
    token = login(username, clave)
    plantillas = llamar("/api/plantillas", token=token)
    for _ in range(8):
        for pl in plantillas:
            ev = llamar("/api/evaluaciones", "POST", {"plantilla_id": pl["id"]}, token)
            for r in ev["respuestas"]:
                dado = random.random()
                valor = "si" if dado < prob_cumple else "no"
                llamar(f"/api/evaluaciones/{ev['id']}/respuestas/{r['pregunta_id']}", "PUT",
                       {"respuesta": valor, "observacion": ""}, token)
            try:
                llamar(f"/api/evaluaciones/{ev['id']}/finalizar", "POST", token=token)
                creadas += 1
            except Exception as e:
                print("Evaluación omitida:", e)
print(f"Listo: {creadas} evaluaciones de ejemplo creadas.")
