"""Ejecuta la Matriz de Pruebas contra la app en memoria o una URL y genera docs/matriz_pruebas.md.

Uso:
    python ejecutar_matriz.py [--escribir] [--url http://127.0.0.1:8000]
"""

from __future__ import annotations

import argparse
from datetime import date
import hashlib
from pathlib import Path
import sys
import time
from typing import Any

from fastapi.testclient import TestClient
import httpx2

from matriz_pruebas import MATRIZ
from servicio.main import app

REGISTRO = Path("docs/matriz_pruebas.md")
ARCHIVO_MATRIZ = Path("matriz_pruebas.py")


def huella_matriz(ruta: Path = ARCHIVO_MATRIZ) -> str:
    return hashlib.sha256(ruta.read_bytes()).hexdigest()[:12]


def evaluar_respuesta(esperado: dict[str, Any], estado: int, texto: str, datos: Any = None) -> list[str]:
    motivos: list[str] = []
    if estado != esperado["estado"]:
        motivos.append(f"estado {estado}, se esperaba {esperado['estado']}")
    for frag in esperado.get("contiene", []):
        if frag not in texto:
            motivos.append(f"falta {frag!r}")
    for frag in esperado.get("no_contiene", []):
        if frag in texto:
            motivos.append(f"no debia aparecer {frag!r}")
    if "fuentes" in esperado and estado == 200 and isinstance(datos, dict):
        fuentes = datos.get("fuentes", [])
        if esperado["fuentes"] == []:
            if fuentes != []:
                motivos.append(f"fuentes esperadas [], obtenidas {fuentes}")
        else:
            for f in esperado["fuentes"]:
                if f not in fuentes:
                    motivos.append(f"falta fuente {f!r} en {fuentes}")
    return motivos


def enviar_peticion(cliente, peticion: dict[str, Any]):
    metodo = peticion["metodo"]
    ruta = peticion["ruta"]
    if "files" in peticion or "data" in peticion:
        return cliente.request(
            metodo, ruta, data=peticion.get("data"), files=peticion.get("files")
        )
    if "contenido" in peticion:
        return cliente.request(
            metodo,
            ruta,
            content=peticion["contenido"],
            headers={"Content-Type": "application/json"},
        )
    return cliente.request(metodo, ruta, json=peticion.get("json"))


def correr_matriz(matriz: list[dict[str, Any]] = MATRIZ, base_url: str | None = None) -> list[dict[str, Any]]:
    resultados: list[dict[str, Any]] = []
    if base_url:
        cm = httpx2.Client(base_url=base_url, timeout=10)
    else:
        cm = TestClient(app, raise_server_exceptions=False)
    with cm as cliente:
        for item in matriz:
            inicio = time.perf_counter()
            r = enviar_peticion(cliente, item["peticion"])
            ms = round((time.perf_counter() - inicio) * 1000)
            try:
                datos = r.json()
            except ValueError:
                datos = None
            motivos = evaluar_respuesta(item["esperado"], r.status_code, r.text, datos)
            resultados.append(
                {
                    "id": item["id"],
                    "tipo": item["tipo"],
                    "escenario": item["escenario"],
                    "cubre": item.get("cubre", []),
                    "estado": r.status_code,
                    "ms": ms,
                    "motivos": motivos,
                }
            )
    return resultados


def escribir_registro(resultados: list[dict[str, Any]], ruta: Path = REGISTRO) -> None:
    cumplidos = sum(1 for r in resultados if not r["motivos"])
    lineas = [
        "# Registro de la Matriz de Pruebas",
        "",
        f"- Fecha: {date.today()}",
        f"- Huella de matriz_pruebas.py: `{huella_matriz()}`",
        f"- Resultado: {cumplidos} de {len(resultados)} escenarios cumplidos",
        "",
        "| ID | Tipo | Escenario | Cubre | Estado | Tiempo | Resultado |",
        "|---|---|---|---|---:|---:|---|",
    ]
    for r in resultados:
        veredicto = "PASA" if not r["motivos"] else "FALLA: " + "; ".join(r["motivos"])
        cubre = ", ".join(r["cubre"])
        lineas.append(
            f"| {r['id']} | {r['tipo']} | {r['escenario']} | {cubre} | {r['estado']} | {r['ms']} ms | {veredicto} |"
        )
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default=None)
    parser.add_argument("--escribir", action="store_true")
    args = parser.parse_args()

    resultados = correr_matriz(MATRIZ, base_url=args.url)
    cumplidos = 0
    for r in resultados:
        ok = not r["motivos"]
        cumplidos += 1 if ok else 0
        print(f"{'PASA ' if ok else 'FALLA'} {r['id']} {r['tipo']:8s} {r['estado']} {r['ms']:4d} ms")
        for motivo in r["motivos"]:
            print(f"      -> {motivo}")
    print(f"\nEscenarios: {cumplidos} de {len(resultados)} cumplidos")
    if args.escribir:
        escribir_registro(resultados)
        print(f"Registro escrito en {REGISTRO}")
    return 0 if cumplidos == len(resultados) else 1


if __name__ == "__main__":
    sys.exit(main())
