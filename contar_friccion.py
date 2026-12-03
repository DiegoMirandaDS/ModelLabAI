"""Cuenta las fricciones registradas en docs/diario_de_friccion.md y verifica cobertura en README.md."""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
import re
import sys
import unicodedata

DIARIO = Path("docs/diario_de_friccion.md")


def normal(texto: str) -> str:
    sin_tildes = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in sin_tildes if unicodedata.category(c) != "Mn")


def secciones(texto: str) -> dict[str, str]:
    """Devuelve {titulo_normalizado: cuerpo} de los encabezados nivel 2 (##)."""
    salida: dict[str, str] = {}
    bloques = re.split(r"(?m)^## ", texto)
    for bloque in bloques[1:]:
        encabezado, _, cuerpo = bloque.partition("\n")
        salida[normal(encabezado.strip())] = cuerpo.strip()
    return salida


def leer_fricciones(ruta: Path = DIARIO) -> list[dict[str, str]]:
    if not ruta.exists():
        return []
    filas: list[dict[str, str]] = []
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        if not linea.startswith("|"):
            continue
        celdas = [c.strip() for c in linea.strip().strip("|").split("|")]
        if len(celdas) == 4 and re.fullmatch(r"FR-\d{2}", celdas[0]):
            filas.append({"id": celdas[0], "seccion": celdas[1], "friccion": celdas[2], "solucion": celdas[3]})
    return filas


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--readme", default=None)
    args = parser.parse_args()
    filas = leer_fricciones()
    conteo = Counter(f["seccion"] for f in filas)
    for sec, n in sorted(conteo.items()):
        print(f"{sec:22s} {n}")
    print(f"\n{len(filas)} fricciones en {len(conteo)} secciones")
    if args.readme:
        titulos = list(secciones(Path(args.readme).read_text(encoding="utf-8")))
        faltan = 0
        for sec in sorted(conteo):
            clave = normal(sec).split()[0]
            if not any(clave in t for t in titulos):
                print(f"FALTA la seccion {sec}")
                faltan += 1
        return 1 if faltan else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
