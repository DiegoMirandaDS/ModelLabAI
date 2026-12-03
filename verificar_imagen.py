"""Ejecuta la imagen Docker de la API en el puerto 8099 y comprueba salud, usuario, secretos y casos."""

from __future__ import annotations

import subprocess
import sys
import time

import httpx2

from casos import CASOS, ejecutar_caso

NOMBRE = "modellab-verificar-imagen"
PUERTO = 8099
BASE = f"http://127.0.0.1:{PUERTO}"


def docker(*args: str) -> tuple[int, str]:
    r = subprocess.run(["docker", *args], capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()


def verificar(imagen: str) -> bool:
    docker("rm", "-f", NOMBRE)
    codigo, salida = docker(
        "run", "-d", "--name", NOMBRE, "-p", f"{PUERTO}:8000", imagen
    )
    if codigo != 0:
        print(f"FALLA IMG-1 arranque del contenedor -> {salida}")
        return False
    try:
        sano = False
        for _ in range(30):
            _, estado = docker(
                "inspect", "-f", "{{.State.Health.Status}}", NOMBRE
            )
            if estado == "healthy":
                sano = True
                break
            time.sleep(1)

        _, usuario = docker("exec", NOMBRE, "id", "-u")
        no_root = usuario.strip() not in ("", "0")

        _, env_out = docker("exec", NOMBRE, "env")
        sin_clave = "GEMINI_API_KEY=" not in env_out or "GEMINI_API_KEY=\n" in (env_out + "\n")

        with httpx2.Client(base_url=BASE, timeout=10) as cliente:
            resultados = [ejecutar_caso(cliente, c) for c in CASOS]
        bien = sum(1 for ok, _, _ in resultados if ok)

        pruebas = [
            ("IMG-1", "contenedor saludable", sano, f"healthy={sano}"),
            ("IMG-2", "usuario sin privilegios", no_root, f"uid={usuario.strip()}"),
            ("IMG-3", "sin clave de API embebida", sin_clave, "GEMINI_API_KEY ausente o vacia"),
            ("IMG-4", "tabla de casos HTTP", bien == len(CASOS), f"{bien} de {len(CASOS)} casos"),
        ]
        cumplidas = 0
        for id_, desc, ok, ev in pruebas:
            print(f"{'PASA ' if ok else 'FALLA'} {id_} {desc} -> {ev}")
            cumplidas += 1 if ok else 0
        print(f"\n{cumplidas} de {len(pruebas)} comprobaciones cumplidas")
        return cumplidas == len(pruebas)
    finally:
        docker("rm", "-f", NOMBRE)


if __name__ == "__main__":
    imagen = sys.argv[1] if len(sys.argv) > 1 else "modellab-ai/api:0.3"
    sys.exit(0 if verificar(imagen) else 1)
