"""Ejecuta los escenarios end-to-end contra la interfaz (:8080) o la API (:8000).

Uso:
    python ejecutar_escenarios.py [--destino interfaz|api] [--dos-veces]
"""

from __future__ import annotations

import argparse
import sys
import time
from typing import Any

import httpx2

from escenarios import ESCENARIOS

DESTINOS = {
    "interfaz": "http://127.0.0.1:8080",
    "api": "http://127.0.0.1:8000",
}


def enviar(base: str, pregunta: str, destino: str) -> httpx2.Response:
    if destino == "interfaz":
        return httpx2.get(base + "/preguntar", params={"texto": pregunta}, timeout=10)
    return httpx2.post(base + "/consultas", json={"pregunta": pregunta}, timeout=10)


def evaluar(escenario: dict[str, Any], respuesta: httpx2.Response) -> list[str]:
    motivos: list[str] = []
    if respuesta.status_code != escenario["estado"]:
        motivos.append(
            f"estado {respuesta.status_code}, se esperaba {escenario['estado']}"
        )
    texto = respuesta.text
    for esperado in escenario.get("contiene", []):
        if esperado not in texto:
            motivos.append(f"falta {esperado!r}")
    for prohibido in escenario.get("no_contiene", []):
        if prohibido in texto:
            motivos.append(f"no debia aparecer {prohibido!r}")
    if "fuentes" in escenario and respuesta.status_code == 200:
        datos = respuesta.json()
        fuentes_obtenidas = datos.get("fuentes", [])
        if escenario["fuentes"] == []:
            if fuentes_obtenidas != []:
                motivos.append(f"se esperaban fuentes vacias, obtenido {fuentes_obtenidas}")
        else:
            for esperada in escenario["fuentes"]:
                if esperada not in fuentes_obtenidas:
                    motivos.append(f"falta fuente {esperada!r} en {fuentes_obtenidas}")
    return motivos


def correr(destino: str = "interfaz") -> list[dict[str, Any]]:
    base = DESTINOS[destino]
    resultados: list[dict[str, Any]] = []
    for esc in ESCENARIOS:
        inicio = time.perf_counter()
        resp = enviar(base, esc["pregunta"], destino)
        latencia_ms = round((time.perf_counter() - inicio) * 1000, 2)
        motivos = evaluar(esc, resp)
        resultados.append(
            {
                "id": esc["id"],
                "categoria": esc["categoria"],
                "descripcion": esc["descripcion"],
                "estado": resp.status_code,
                "latencia_ms": latencia_ms,
                "motivos": motivos,
            }
        )
    return resultados


def firma(resultados: list[dict[str, Any]]) -> list[tuple]:
    return [(r["id"], r["estado"], tuple(r["motivos"])) for r in resultados]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destino", choices=tuple(DESTINOS), default="interfaz")
    parser.add_argument("--dos-veces", action="store_true")
    args = parser.parse_args()

    try:
        primera = correr(args.destino)
    except httpx2.HTTPError as err:
        print(f"No se pudo conectar a {DESTINOS[args.destino]}: {err}")
        return 1

    cumplidos = sum(1 for r in primera if not r["motivos"])
    for r in primera:
        estado = "PASA " if not r["motivos"] else "FALLA"
        detalle = f"{r['latencia_ms']} ms" if not r["motivos"] else "; ".join(r["motivos"])
        print(f"{estado} {r['id']} [{r['categoria']}] -> {detalle}")
    print(f"\n{cumplidos} de {len(primera)} escenarios cumplidos ({args.destino})")

    if args.dos_veces:
        segunda = correr(args.destino)
        if firma(primera) != firma(segunda):
            print("FALLA repetibilidad: dos corridas dieron resultados distintos")
            return 1
        print("Repetibilidad confirmada: dos corridas identicas")

    return 0 if cumplidos == len(primera) else 1


if __name__ == "__main__":
    sys.exit(main())
