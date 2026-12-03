"""Genera y comprueba docs/api.md a partir del contrato OpenAPI y ejecuciones reales.

Uso:
    python generar_api_md.py              # escribe docs/api.md
    python generar_api_md.py --comprobar  # verifica que docs/api.md esta al dia
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys
import tempfile

from fastapi.testclient import TestClient

from ejemplos_api import EJEMPLOS
from servicio.main import app

DESTINO = Path("docs/api.md")


def _normalizar_volatiles(datos):
    if isinstance(datos, dict):
        copia = {}
        for k, v in datos.items():
            if k == "trace_id":
                copia[k] = "<uuid-trace-id>"
            else:
                copia[k] = _normalizar_volatiles(v)
        return copia
    if isinstance(datos, list):
        return [_normalizar_volatiles(x) for x in datos]
    return datos


def construir_markdown() -> str:
    with tempfile.TemporaryDirectory() as tmp:
        orig_traza = os.environ.get("API_TRAZAS_PATH")
        orig_mod = os.environ.get("MODELO")
        orig_key = os.environ.get("GEMINI_API_KEY")
        try:
            os.environ["API_TRAZAS_PATH"] = str(Path(tmp) / "trazas_api_doc.jsonl")
            os.environ["MODELO"] = "simulado"
            os.environ["GEMINI_API_KEY"] = ""

            cliente = TestClient(app, raise_server_exceptions=False)
            openapi = cliente.get("/openapi.json").json()

            lineas = [
                f"# Referencia de la API · {openapi['info']['title']} v{openapi['info']['version']}",
                "",
                "Documento generado automáticamente ejecutando `ejemplos_api.py` contra `servicio/main.py` en modo simulado (`python generar_api_md.py`).",
                "",
                "## Endpoints publicados (OpenAPI)",
                "",
                "| Método | Ruta | Resumen |",
                "|---|---|---|",
            ]
            for ruta, metodos in sorted(openapi["paths"].items()):
                for metodo, spec in sorted(metodos.items()):
                    lineas.append(f"| `{metodo.upper()}` | `{ruta}` | {spec.get('summary', '')} |")

            lineas.extend(["", "## Ejemplos ejecutados", ""])
            for ej in EJEMPLOS:
                if "files" in ej or "data" in ej:
                    r = cliente.request(
                        ej["metodo"], ej["ruta"], data=ej.get("data"), files=ej.get("files")
                    )
                else:
                    r = cliente.request(ej["metodo"], ej["ruta"], json=ej.get("json"))
                assert r.status_code == ej["esperado"], (
                    f"{ej['id']}: esperado {ej['esperado']}, obtenido {r.status_code}"
                )
                cuerpo = _normalizar_volatiles(r.json())
                lineas.extend([
                    f"### {ej['id']} · {ej['titulo']}",
                    "",
                    f"- **Petición:** `{ej['metodo']} {ej['ruta']}`",
                    f"- **Estado HTTP:** `{r.status_code}`",
                    "",
                    "```json",
                    json.dumps(cuerpo, ensure_ascii=False, indent=2),
                    "```",
                    "",
                ])
            return "\n".join(lineas).strip() + "\n"
        finally:
            for k, v in (("API_TRAZAS_PATH", orig_traza), ("MODELO", orig_mod), ("GEMINI_API_KEY", orig_key)):
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--comprobar", action="store_true")
    args = parser.parse_args()
    generado = construir_markdown()
    if args.comprobar:
        if not DESTINO.exists():
            print(f"FALLA API-1 no existe {DESTINO}")
            print("\n0 de 1 comprobaciones cumplidas")
            return 1
        actual = DESTINO.read_text(encoding="utf-8")
        if actual != generado:
            print(f"FALLA API-1 {DESTINO} esta desactualizado; ejecuta python generar_api_md.py")
            print("\n0 de 1 comprobaciones cumplidas")
            return 1
        print(f"PASA  API-1 {DESTINO} coincide con el servicio y OpenAPI ({len(EJEMPLOS)} ejemplos)")
        print("\n1 de 1 comprobaciones cumplidas")
        return 0
    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    DESTINO.write_text(generado, encoding="utf-8")
    print(f"Referencia escrita en {DESTINO} ({len(EJEMPLOS)} ejemplos)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
