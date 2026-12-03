"""Verifica la prueba de transferencia y la coherencia de sus observaciones (Unidad 3.6)."""

from __future__ import annotations

from pathlib import Path
import sys

import transferencia

CAUSAS_VALIDAS = ("documentacion", "producto", "entorno", "verificacion")
ESTADOS_VALIDOS = ("resuelta", "limitacion", "abierta")


def cantidad_y_formato() -> tuple[bool, str]:
    obs = transferencia.OBSERVACIONES
    if len(obs) < 4:
        return False, f"hay {len(obs)} observaciones y se piden al menos 4"
    ids = [o["id"] for o in obs]
    if len(set(ids)) != len(ids):
        return False, "hay IDs repetidos"
    problemas = []
    for o in obs:
        if o.get("causa") not in CAUSAS_VALIDAS:
            problemas.append(f"{o['id']}: causa invalida {o.get('causa')!r}")
        if o.get("estado") not in ESTADOS_VALIDOS:
            problemas.append(f"{o['id']}: estado invalido {o.get('estado')!r}")
        if not o.get("accion"):
            problemas.append(f"{o['id']}: sin accion")
    if problemas:
        return False, "; ".join(problemas)
    return True, f"{len(obs)} observaciones registradas"


def sin_abiertas() -> tuple[bool, str]:
    abiertas = [o["id"] for o in transferencia.OBSERVACIONES if o.get("estado") == "abierta"]
    if abiertas:
        return False, f"observaciones abiertas sin cerrar: {abiertas}"
    return True, "ninguna observacion quedo abierta"


def producto_en_limitaciones() -> tuple[bool, str]:
    lim_path = Path("docs/limitaciones.md")
    if not lim_path.exists():
        return False, "no existe docs/limitaciones.md"
    texto = lim_path.read_text(encoding="utf-8")
    de_producto = [o["id"] for o in transferencia.OBSERVACIONES if o.get("causa") == "producto"]
    faltan = [oid for oid in de_producto if f"transferencia:{oid}" not in texto]
    if faltan:
        return False, f"observaciones de producto ausentes en docs/limitaciones.md: {faltan}"
    return True, f"observaciones de producto trazadas: {de_producto}"


def diario_presente() -> tuple[bool, str]:
    ruta = Path("docs/diario_de_friccion.md")
    if not ruta.exists():
        return False, "no existe docs/diario_de_friccion.md"
    return True, "docs/diario_de_friccion.md presente"


COMPROBACIONES = [
    ("TRA-1", "observaciones completas y validas", cantidad_y_formato),
    ("TRA-2", "sin observaciones abiertas", sin_abiertas),
    ("TRA-3", "causas de producto trazadas a limitaciones", producto_en_limitaciones),
    ("TRA-4", "diario de friccion presente", diario_presente),
]


def ejecutar() -> bool:
    cumplidas = 0
    for id_, desc, fn in COMPROBACIONES:
        ok, ev = fn()
        print(f"{'PASA ' if ok else 'FALLA'} {id_} {desc} -> {ev}")
        cumplidas += 1 if ok else 0
    print(f"\n{cumplidas} de {len(COMPROBACIONES)} comprobaciones cumplidas")
    return cumplidas == len(COMPROBACIONES)


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)
