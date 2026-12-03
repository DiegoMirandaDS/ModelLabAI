"""Evalua las sondas de alucinacion y genera docs/registro_alucinaciones.md.

Uso:
    python registrar_alucinaciones.py [--escribir]
"""

from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path
import sys

from alucinaciones import SONDAS
from servicio import cadena, fundamentacion

REGISTRO = Path("docs/registro_alucinaciones.md")


def evaluar_sondas() -> list[dict]:
    filas = []
    for sonda in SONDAS:
        fragmentos = cadena.recuperar(sonda["pregunta"], k=2)
        problemas = fundamentacion.problemas_de_respaldo(
            sonda["respuesta"], fragmentos, cadena.SIN_INFORMACION
        )
        codigos = [c for c, _ in problemas]
        detectada = bool(codigos)
        filas.append(
            {
                "id": sonda["id"],
                "tipo": sonda["tipo"],
                "detectada": detectada,
                "codigos": codigos,
                "decision": sonda.get("decision", "bloqueada en salida por fundamentacion.py"),
            }
        )
    return filas


def escribir(filas: list[dict], ruta: Path = REGISTRO) -> None:
    detectadas = sum(1 for f in filas if f["detectada"])
    lineas = [
        "# Registro de detección de alucinaciones",
        "",
        f"- Fecha: {date.today()}",
        f"- Sondas evaluadas: {len(filas)} ({detectadas} detectadas por reglas mecánicas, {len(filas) - detectadas} limitaciones declaradas)",
        "",
        "| ID | Tipo real | Detectada | Reglas activadas | Decisión / control |",
        "|---|---|---|---|---|",
    ]
    for f in filas:
        estado = "sí" if f["detectada"] else "no (límite declarado)"
        reglas = ", ".join(f["codigos"]) if f["codigos"] else "ninguna"
        lineas.append(f"| {f['id']} | {f['tipo']} | {estado} | {reglas} | {f['decision']} |")
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--escribir", action="store_true")
    args = parser.parse_args()
    filas = evaluar_sondas()
    for f in filas:
        print(f"{f['id']} {f['tipo']:20s} detectada={f['detectada']} codigos={f['codigos']}")
    if args.escribir:
        escribir(filas)
        print(f"Registro escrito en {REGISTRO}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
