"""Prueba en frio: clona el repositorio actual en un directorio temporal limpio,
arranca el servicio sin archivos no versionados ni claves y verifica respuesta HTTP.

Uso:
    python probar_en_frio.py
"""

from __future__ import annotations

import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time

import httpx2


def _puerto_libre() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def ejecutar() -> bool:
    pasos: list[tuple[str, bool, str]] = []
    with tempfile.TemporaryDirectory(prefix="modellab-frio-") as tmp:
        clon = Path(tmp) / "clon"
        r_clone = subprocess.run(
            ["git", "clone", "--quiet", ".", str(clon)],
            capture_output=True,
            text=True,
        )
        pasos.append((
            "FRIO-1 clonar repositorio limpio",
            r_clone.returncode == 0,
            "clon limpio creado" if r_clone.returncode == 0 else r_clone.stderr.strip(),
        ))
        if r_clone.returncode != 0:
            return _imprimir(pasos, 5)

        sin_env = not (clon / ".env").exists() and (clon / ".env.example").exists()
        pasos.append((
            "FRIO-2 sin .env y con .env.example",
            sin_env,
            "clon sin secretos locales" if sin_env else "estado inesperado de .env",
        ))

        r_ver = subprocess.run(
            [sys.executable, "verificar_servicio.py"],
            cwd=clon,
            capture_output=True,
            text=True,
            env={**os.environ, "MODELO": "simulado", "GEMINI_API_KEY": ""},
        )
        pasos.append((
            "FRIO-3 verificar_servicio en clon",
            r_ver.returncode == 0,
            "verificar_servicio.py paso en el clon" if r_ver.returncode == 0 else r_ver.stdout[-120:],
        ))

        puerto = _puerto_libre()
        proc = subprocess.Popen(
            [
                sys.executable, "-m", "uvicorn", "servicio.main:app",
                "--host", "127.0.0.1", "--port", str(puerto), "--log-level", "error",
            ],
            cwd=clon,
            env={**os.environ, "MODELO": "simulado", "GEMINI_API_KEY": ""},
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        try:
            salud_ok = False
            for _ in range(40):
                try:
                    r_s = httpx2.get(f"http://127.0.0.1:{puerto}/salud", timeout=1)
                    if r_s.status_code == 200 and r_s.json().get("estado") == "ok":
                        salud_ok = True
                        break
                except httpx2.HTTPError:
                    time.sleep(0.15)
            pasos.append((
                "FRIO-4 arranque HTTP y /salud",
                salud_ok,
                f"GET 127.0.0.1:{puerto}/salud -> 200 ok" if salud_ok else "no respondio /salud",
            ))

            if salud_ok:
                r_q = httpx2.post(
                    f"http://127.0.0.1:{puerto}/consultas",
                    json={"pregunta": "¿Por qué se conserva el valor 10 de Charge Amount?"},
                    timeout=5,
                )
                ok_q = (
                    r_q.status_code == 200
                    and any("iranian-churn.md" in f for f in r_q.json().get("fuentes", []))
                )
                pasos.append((
                    "FRIO-5 consulta con fuente en clon",
                    ok_q,
                    f"fuentes={r_q.json().get('fuentes')}" if ok_q else f"estado {r_q.status_code}",
                ))
            else:
                pasos.append(("FRIO-5 consulta con fuente en clon", False, "omitida por fallo previo"))
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()

    return _imprimir(pasos, 5)


def _imprimir(pasos: list[tuple[str, bool, str]], total: int) -> bool:
    cumplidas = 0
    for nombre, ok, ev in pasos:
        print(f"{'PASA ' if ok else 'FALLA'} {nombre} -> {ev}")
        cumplidas += 1 if ok else 0
    print(f"\n{cumplidas} de {total} pasos cumplidos")
    return cumplidas == total


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)
