"""Genera o actualiza la zona automatica de docs/registro_ejecucion.md conservando las secciones manuales."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import re
import subprocess
import sys

import httpx2

import ejecutar_escenarios as ee

REGISTRO = Path("docs/registro_ejecucion.md")
INICIO, FIN = "<!-- AUTO:INICIO -->", "<!-- AUTO:FIN -->"

PLANTILLA_MANUAL = """
## Qué se observó

[COMPLETAR]

## Qué no se probó

[COMPLETAR]

## Siguiente paso

[COMPLETAR]
"""


def _git(*args: str) -> str:
    r = subprocess.run(["git", *args], capture_output=True, text=True)
    return r.stdout.strip()


def _contar_pytest() -> tuple[int, int]:
    r = subprocess.run(
        [sys.executable, "-m", "pytest", "-q"],
        capture_output=True,
        text=True,
    )
    salida = r.stdout + "\n" + r.stderr
    pasan = sum(int(x) for x in re.findall(r"(\d+) passed", salida))
    fallan = sum(int(x) for x in re.findall(r"(\d+) (?:failed|error)", salida))
    return pasan, fallan


def generar_zona_automatica() -> str:
    commit = _git("rev-parse", "--short", "HEAD") or "sin-commit"
    sucio = bool(_git("status", "--short", "--untracked-files=no"))
    estado_git = "con cambios sin confirmar" if sucio else "sin cambios"

    salud_api = httpx2.get(ee.DESTINOS["api"] + "/salud", timeout=5).json()
    salud_ui = httpx2.get(ee.DESTINOS["interfaz"] + "/salud", timeout=5).json()
    modo_modelo = salud_api.get("modelo", "simulado")

    resultados = ee.correr("interfaz")
    cumplidos = sum(1 for r in resultados if not r["motivos"])
    pasan, fallan = _contar_pytest()

    lineas = [
        INICIO,
        "# Registro de ejecución completa",
        "",
        "| Campo | Valor |",
        "|---|---|",
        f"| Fecha (UTC) | {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')} |",
        f"| Commit del código | {commit} ({estado_git}) |",
        f"| Destino probado | interfaz ({ee.DESTINOS['interfaz']}) -> api ({ee.DESTINOS['api']}) |",
        f"| Salud interfaz | {salud_ui.get('estado', 'desconocido')} |",
        "",
        "## Componentes ejecutados",
        "",
        "| Componente | Modo | Detalle |",
        "|---|---|---|",
        "| Perfilador Python (`src/perfilador_generico.py`) | real | Perfilado determinista local |",
        "| Corpus técnico (`docs/rag/`) | real | Recuperación léxica sobre secciones Markdown |",
        f"| Modelo (`servicio/modelo.py`) | {modo_modelo} | clave_modelo={salud_api.get('clave_modelo', 'sin clave')} |",
        "| Servicio FastAPI (`servicio/main.py`) | real | HTTP en puerto 8000 |",
        "| Interfaz web (`interfaz/main.py`) | real | HTTP en puerto 8080 |",
        "",
        f"Escenarios: {cumplidos} de {len(resultados)} cumplidos",
        f"Pruebas automáticas: {pasan} pasan, {fallan} fallan",
        "",
        "| Escenario | Categoría | Resultado |",
        "|---|---|---|",
    ]
    for r in resultados:
        veredicto = "pasa" if not r["motivos"] else "falla"
        lineas.append(f"| {r['id']} | {r['categoria']} | {veredicto} |")
    lineas.append("")
    lineas.append(FIN)
    return "\n".join(lineas)


def main() -> int:
    try:
        auto = generar_zona_automatica()
    except httpx2.HTTPError as err:
        print(f"ERROR: la interfaz o la API no responden: {err}")
        return 1

    manual = PLANTILLA_MANUAL
    if REGISTRO.exists():
        anterior = REGISTRO.read_text(encoding="utf-8")
        if FIN in anterior:
            manual = anterior.split(FIN, 1)[1]

    REGISTRO.parent.mkdir(parents=True, exist_ok=True)
    REGISTRO.write_text(auto + manual, encoding="utf-8")
    print(f"Registro actualizado en {REGISTRO}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
