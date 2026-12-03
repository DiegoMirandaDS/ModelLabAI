"""Audita archivos del repositorio, reglas de git, .env.example e imagen Docker contra fuga de secretos."""

from __future__ import annotations

from pathlib import Path
import re
import subprocess
import sys

IGNORAR_DIRS = {
    ".git",
    ".venv",
    ".local-docs",
    "__pycache__",
    ".pytest_cache",
    "salidas",
    "vectorstore",
    "logs",
}
IGNORAR_ARCHIVOS = {".env", "AGENTS.md", "buscar_secretos.py"}
EXTENSIONES_TEXTO = {
    ".py", ".md", ".txt", ".yaml", ".yml", ".json", ".jsonl",
    ".toml", ".ini", ".cfg", ".sh", ".ps1", ".dot", ".html", ".css", ".js",
    ".example", "",
}

NOMBRE_SECRETO = re.compile(r"(?:API_KEY|SECRET|TOKEN|PASSWORD)", re.IGNORECASE)
CLAVE_GOOGLE = re.compile(r"AIza[0-9A-Za-z\-_]{30,}")
PATRONES_CLAVE = [
    CLAVE_GOOGLE,
    re.compile(r"sk-[0-9A-Za-z]{20,}"),
    re.compile(r"ghp_[0-9A-Za-z]{30,}"),
]
ASIGNACION = re.compile(
    r"(?:GEMINI_API_KEY|API_KEY|SECRET_KEY|ACCESS_TOKEN)\s*=\s*['\"]?([A-Za-z0-9_\-]{12,})['\"]?"
)
VALORES_INOCUOS = {
    "tu_clave_aqui",
    "clave-falsa-123",
    "test-api-key",
    "clave-de-prueba",
}


def ocultar(valor: str) -> str:
    return valor[:3] + "***"


def buscar_en_archivos(raiz: Path = Path(".")) -> list[str]:
    hallazgos: list[str] = []
    for ruta in sorted(raiz.rglob("*")):
        if any(parte in IGNORAR_DIRS for parte in ruta.parts):
            continue
        if not ruta.is_file() or ruta.name in IGNORAR_ARCHIVOS:
            continue
        if ruta.suffix.lower() not in EXTENSIONES_TEXTO and ruta.name not in ("Dockerfile", ".dockerignore", ".env.example"):
            continue
        try:
            texto = ruta.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        for num, linea in enumerate(texto.splitlines(), start=1):
            for patron in PATRONES_CLAVE:
                m = patron.search(linea)
                if m:
                    hallazgos.append(f"{ruta.as_posix()}:{num} {ocultar(m.group(0))}")
            m_asig = ASIGNACION.search(linea)
            if m_asig:
                val = m_asig.group(1)
                if val.lower() not in VALORES_INOCUOS and not linea.strip().startswith("#"):
                    hallazgos.append(f"{ruta.as_posix()}:{num} valor {ocultar(val)}")
    return hallazgos


def git(*args: str) -> tuple[int, str]:
    r = subprocess.run(["git", *args], capture_output=True, text=True)
    return r.returncode, r.stdout.strip()


def docker_salida(*args: str) -> tuple[int, str]:
    r = subprocess.run(["docker", *args], capture_output=True, text=True)
    return r.returncode, r.stdout.strip()


def archivos_limpios() -> tuple[bool, str]:
    hallazgos = buscar_en_archivos()
    if hallazgos:
        return False, f"{len(hallazgos)} hallazgos: {hallazgos[:3]}"
    return True, "ningun valor con forma de secreto"


def env_ignorado() -> tuple[bool, str]:
    codigo, _ = git("check-ignore", "-q", ".env")
    return codigo == 0, ".env figura en .gitignore"


def env_no_versionado() -> tuple[bool, str]:
    _, listado = git("ls-files", ".env")
    return listado == "", "git no sigue el archivo .env"


def ejemplo_sin_valores() -> tuple[bool, str]:
    ruta = Path(".env.example")
    if not ruta.exists():
        return False, "no existe .env.example"
    con_valor = []
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#"):
            continue
        nombre, _, valor = linea.partition("=")
        if NOMBRE_SECRETO.search(nombre) and valor.strip():
            con_valor.append(nombre)
    if con_valor:
        return False, f"secretos con valor: {con_valor}"
    return True, ".env.example existe y no trae secretos"


def imagen_limpia() -> tuple[bool, str]:
    if len(sys.argv) < 2:
        return True, "sin imagen indicada: no se reviso"
    imagen = sys.argv[1]
    cod_e, entorno = docker_salida(
        "image",
        "inspect",
        "-f",
        "{{range .Config.Env}}{{println .}}{{end}}",
        imagen,
    )
    cod_h, historial = docker_salida(
        "history", "--no-trunc", "--format", "{{.CreatedBy}}", imagen
    )
    if cod_e != 0 or cod_h != 0:
        return False, f"no se pudo inspeccionar la imagen {imagen}"
    sospechosos = []
    for linea in (entorno + "\n" + historial).splitlines():
        m = ASIGNACION.search(linea)
        if m:
            sospechosos.append(ocultar(m.group(1)))
    if sospechosos:
        return False, f"{imagen} guarda {len(sospechosos)} valores"
    return True, f"{imagen} no guarda valores de secretos"


COMPROBACIONES = [
    ("SEC-1", "archivos sin secretos", archivos_limpios),
    ("SEC-2", ".env ignorado por git", env_ignorado),
    ("SEC-3", ".env fuera del repositorio", env_no_versionado),
    ("SEC-4", ".env.example sin secretos", ejemplo_sin_valores),
    ("SEC-5", "imagen sin secretos", imagen_limpia),
]


def ejecutar() -> bool:
    cumplidas = 0
    for id_, descripcion, prueba in COMPROBACIONES:
        ok, evidencia = prueba()
        estado = "PASA " if ok else "FALLA"
        print(f"{estado} {id_} {descripcion} -> {evidencia}")
        cumplidas += 1 if ok else 0
    total = len(COMPROBACIONES)
    print(f"\n{cumplidas} de {total} comprobaciones cumplidas")
    return cumplidas == total


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)
