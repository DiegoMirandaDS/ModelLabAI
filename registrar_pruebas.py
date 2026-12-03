"""Comprueba la cobertura de casos.py, ejecuta contra HTTP real y escribe docs/registro_pruebas.md."""

from __future__ import annotations

from datetime import date
import json
import os
import sys

import httpx2

from casos import CASOS, ejecutar_caso

RUTA = "docs/registro_pruebas.md"
ESTADOS_OBLIGATORIOS = (404, 405, 422)
COLUMNAS = (
    "Caso",
    "Descripción",
    "Petición",
    "Esperado",
    "Obtenido",
    "Resultado",
)


def verificar_cobertura(casos: list[dict]) -> list[str]:
    errores: list[str] = []
    validos = [c for c in casos if c["id"].startswith("V-")]
    invalidos = [c for c in casos if c["id"].startswith("I-")]
    if len(validos) < 3:
        errores.append(f"hay {len(validos)} casos validos y se piden 3")
    if len(invalidos) < 5:
        errores.append(f"hay {len(invalidos)} casos invalidos y se piden 5")
    esperados = {c["estado"] for c in invalidos}
    for estado in ESTADOS_OBLIGATORIOS:
        if estado not in esperados:
            errores.append(f"ningun caso invalido espera el estado {estado}")
    return errores


def describir(caso: dict) -> str:
    cuerpo = caso.get("contenido")
    if cuerpo is None and "json" in caso:
        cuerpo = json.dumps(caso["json"], ensure_ascii=False)
    elif cuerpo is None and ("files" in caso or "data" in caso):
        partes = []
        if "files" in caso:
            nombres = [val[0] for val in caso["files"].values()]
            partes.append("archivo=" + ",".join(nombres))
        if "data" in caso:
            partes.append(json.dumps(caso["data"], ensure_ascii=False))
        cuerpo = " ".join(partes)
    texto = f"{caso['metodo']} {caso['ruta']}"
    if cuerpo:
        corto = cuerpo if len(cuerpo) <= 44 else cuerpo[:44] + "..."
        texto += f" {corto}"
    return texto.replace("|", "/")


def registrar(base_url: str) -> tuple[int, int]:
    filas = []
    with httpx2.Client(base_url=base_url, timeout=10) as cliente:
        for caso in CASOS:
            ok, estado, _ = ejecutar_caso(cliente, caso)
            filas.append((caso, ok, estado))
    cumplidos = sum(1 for _, ok, _ in filas if ok)
    lineas = [
        "# Registro de pruebas de la API",
        f"Fecha: {date.today()}",
        f"Servicio probado: {base_url} (cliente: httpx2)",
        f"Resultado: {cumplidos} de {len(filas)} casos cumplidos",
        "",
        "| " + " | ".join(COLUMNAS) + " |",
        "|" + "---|" * len(COLUMNAS),
    ]
    for caso, ok, estado in filas:
        veredicto = "PASA" if ok else "FALLA"
        lineas.append(
            f"| {caso['id']} | {caso['descripcion']} "
            f"| `{describir(caso)}` | {caso['estado']} "
            f"| {estado} | {veredicto} |"
        )
    os.makedirs("docs", exist_ok=True)
    with open(RUTA, "w", encoding="utf-8") as archivo:
        archivo.write("\n".join(lineas) + "\n")
    return cumplidos, len(filas)


if __name__ == "__main__":
    base = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"
    errores = verificar_cobertura(CASOS)
    for error in errores:
        print("ERROR:", error)
    if errores:
        sys.exit(1)
    try:
        cumplidos, total = registrar(base)
    except httpx2.ConnectError:
        sys.exit(f"No se pudo conectar a {base}. Arranca el servicio.")
    print(f"Registro escrito en {RUTA}: {cumplidos} de {total} casos")
    sys.exit(0 if cumplidos == total else 1)
