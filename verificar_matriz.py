"""Verifica seis reglas sobre matriz_pruebas.py y docs/matriz_pruebas.md (Unidad 3.5)."""

from __future__ import annotations

from pathlib import Path
import re
import sys

from ejecutar_matriz import REGISTRO, correr_matriz, huella_matriz
from ficha_datos import cargar as cargar_ficha
from matriz_pruebas import MATRIZ

MINIMO_ESCENARIOS = 4
TIPOS_OBLIGATORIOS = ("valido", "invalido", "borde")


def cantidad_y_tipos() -> tuple[bool, str]:
    ids = [m["id"] for m in MATRIZ]
    tipos = {m["tipo"] for m in MATRIZ}
    problemas = []
    if len(MATRIZ) < MINIMO_ESCENARIOS:
        problemas.append(f"hay {len(MATRIZ)} escenarios y se piden {MINIMO_ESCENARIOS}")
    if len(set(ids)) != len(ids):
        problemas.append("hay identificadores repetidos")
    faltan = [t for t in TIPOS_OBLIGATORIOS if t not in tipos]
    if faltan:
        problemas.append(f"faltan tipos {faltan}")
    if problemas:
        return False, "; ".join(problemas)
    return True, f"{len(MATRIZ)} escenarios con tipos {sorted(tipos)}"


def cubre_imprescindibles() -> tuple[bool, str]:
    ficha = cargar_ficha()
    imprescindibles = set(ficha["cajones"]["Imprescindible"])
    cubiertos = {r for m in MATRIZ for r in m.get("cubre", [])}
    faltan = sorted(imprescindibles - cubiertos)
    if faltan:
        return False, f"imprescindibles sin escenario: {faltan}"
    return True, f"cubre todos los imprescindibles: {sorted(imprescindibles)}"


def ids_validos_en_ficha() -> tuple[bool, str]:
    ficha = cargar_ficha()
    validos = set(ficha["rf"]) | set(ficha["rnf"]) | {c["id"] for c in ficha["criterios"]}
    invalidos = sorted({r for m in MATRIZ for r in m.get("cubre", []) if r not in validos})
    if invalidos:
        return False, f"referencias inexistentes en la ficha: {invalidos}"
    return True, "todas las referencias RF/RNF/CA existen en la ficha"


def escenarios_pasan() -> tuple[bool, str]:
    resultados = correr_matriz(MATRIZ)
    fallan = [r["id"] for r in resultados if r["motivos"]]
    if fallan:
        return False, f"fallan {fallan}"
    return True, f"{len(resultados)} de {len(resultados)} escenarios cumplidos"


def registro_existente() -> tuple[bool, str]:
    if not REGISTRO.exists():
        return False, f"no existe {REGISTRO} (ejecuta python ejecutar_matriz.py --escribir)"
    texto = REGISTRO.read_text(encoding="utf-8")
    if "FALLA:" in texto:
        return False, "el registro contiene fallas sin resolver"
    return True, f"{REGISTRO} presente y sin fallas"


def huella_vigente() -> tuple[bool, str]:
    if not REGISTRO.exists():
        return False, f"no existe {REGISTRO}"
    texto = REGISTRO.read_text(encoding="utf-8")
    m = re.search(r"Huella de matriz_pruebas\.py: `([0-9a-f]+)`", texto)
    actual = huella_matriz()
    if not m or m.group(1) != actual:
        return False, f"registro desactualizado (actual {actual}, registrado {m.group(1) if m else 'ninguno'})"
    return True, f"huella vigente {actual}"


COMPROBACIONES = [
    ("MAT-1", "cantidad minima y tres tipos", cantidad_y_tipos),
    ("MAT-2", "cubre todos los RF imprescindibles", cubre_imprescindibles),
    ("MAT-3", "referencias validas contra la ficha", ids_validos_en_ficha),
    ("MAT-4", "todos los escenarios pasan", escenarios_pasan),
    ("MAT-5", "registro generado sin fallas", registro_existente),
    ("MAT-6", "huella del registro vigente", huella_vigente),
]


def ejecutar() -> bool:
    cumplidas = 0
    for id_, descripcion, prueba in COMPROBACIONES:
        try:
            ok, evidencia = prueba()
        except Exception as error:  # noqa: BLE001
            ok, evidencia = False, f"error: {error!r}"
        estado = "PASA " if ok else "FALLA"
        print(f"{estado} {id_} {descripcion} -> {evidencia}")
        cumplidas += 1 if ok else 0
    print(f"\n{cumplidas} de {len(COMPROBACIONES)} comprobaciones cumplidas")
    return cumplidas == len(COMPROBACIONES)


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)
