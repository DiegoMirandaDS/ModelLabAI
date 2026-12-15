"""Verifica ocho reglas sobre README.md cruzandolo con el proyecto (Unidad 3.6).

Uso:
    python verificar_readme.py
"""

from __future__ import annotations

from pathlib import Path
import re
import subprocess
import sys

import buscar_secretos
from contar_friccion import normal, secciones

README = Path("README.md")
SECCIONES = {
    "requisitos": "Requisitos",
    "instalacion": "Instalación",
    "configuracion": "Configuración",
    "arrancar": "Cómo arrancar",
    "comprobar": "Cómo comprobar",
    "pruebas": "Pruebas",
    "decisiones": "Decisiones",
    "limitaciones": "Limitaciones",
    "estructura": "Estructura",
    "problemas": "Problemas frecuentes",
}
MODULOS = {"pytest", "venv", "uvicorn", "pip", "src"}
PERMITIDAS = {".env", ".venv", "salidas/api/trazas_api.jsonl", "logs/consultas.jsonl"}
EXTENSIONES = (".py", ".md", ".yaml", ".txt", ".png", ".example")


def cuerpo_de(texto: str, clave: str) -> str:
    for titulo, cuerpo in secciones(texto).items():
        if clave in titulo:
            return cuerpo
    return ""


def candidatos(texto: str) -> list[str]:
    comandos: list[str] = []
    for bloque in re.findall(r"```[^\n]*\n(.*?)```", texto, re.S):
        comandos += [ln.strip() for ln in bloque.splitlines()]
    sin_bloques = re.sub(r"```.*?```", "", texto, flags=re.S)
    comandos += re.findall(r"`([^`\n]+)`", sin_bloques)
    return [c for c in comandos if c and not c.startswith("#")]


def secciones_presentes(texto: str) -> tuple[bool, str]:
    titulos = list(secciones(texto))
    faltan = [
        nombre for clave, nombre in SECCIONES.items()
        if not any(clave in t for t in titulos)
    ]
    if faltan:
        return False, "faltan las secciones: " + ", ".join(faltan)
    return True, f"{len(SECCIONES)} secciones presentes"


def variables(texto: str) -> tuple[bool, str]:
    declaradas = set(
        re.findall(
            r"^([A-Z][A-Z0-9_]*)=",
            Path(".env.example").read_text(encoding="utf-8"),
            re.M,
        )
    )
    leidas: set[str] = set()
    for ruta in Path("servicio").glob("*.py"):
        leidas |= set(
            re.findall(r'environ\.get\("([A-Z0-9_]+)"', ruta.read_text(encoding="utf-8"))
        )
    cuerpo = cuerpo_de(texto, "configuracion")
    lineas: dict[str, str] = {}
    for n in re.findall(r"`([A-Z][A-Z0-9_]{2,})`", cuerpo):
        if n in declaradas or n in leidas:
            lineas[n] = next(ln for ln in cuerpo.splitlines() if f"`{n}`" in ln)
    problemas = []
    for n in sorted(leidas - declaradas):
        problemas.append(f"{n} se lee en el codigo y no esta en .env.example")
    for n in sorted(declaradas - set(lineas)):
        problemas.append(f"{n} no esta documentada en el README")
    etiqueta = re.compile(r"\((secreto|configuracion)\)")
    for n, linea in sorted(lineas.items()):
        if not etiqueta.search(normal(linea)):
            problemas.append(f"{n} no dice si es secreto o configuracion")
    if problemas:
        return False, "; ".join(problemas)
    return True, f"{len(declaradas)} variables, todas documentadas"


def comandos_validos(texto: str) -> tuple[bool, str]:
    problemas, vistos = [], 0
    for c in candidatos(texto):
        m = re.match(r"python3?\s+(-m\s+([a-zA-Z0-9_]+)|(\S+\.py))", c)
        if m:
            vistos += 1
            if m.group(2) and m.group(2) not in MODULOS:
                problemas.append(f"modulo desconocido: {c}")
            if m.group(3) and not Path(m.group(3)).is_file():
                problemas.append(f"no existe {m.group(3)}")
        m_cp = re.match(r"cp\s+(\S+)\s+\S+$", c)
        if m_cp:
            vistos += 1
            if not Path(m_cp.group(1)).is_file():
                problemas.append(f"no existe {m_cp.group(1)}")
        m_pip = re.search(r"pip install -r\s+(\S+)", c)
        if m_pip:
            vistos += 1
            if not Path(m_pip.group(1)).is_file():
                problemas.append(f"no existe {m_pip.group(1)}")
    if vistos == 0:
        return False, "el README no trae ningun comando que ejecutar"
    if problemas:
        return False, "; ".join(sorted(set(problemas)))
    return True, f"{vistos} comandos apuntan a archivos que existen"


def rutas_validas(texto: str) -> tuple[bool, str]:
    problemas, vistas = [], set()
    for c in re.findall(r"`([^`\s]+)`", texto):
        if c.startswith(("/", "http")) or c in PERMITIDAS:
            continue
        if re.search(r"[{}*<>=$:]", c):
            continue
        if "/" in c or c.endswith(EXTENSIONES):
            vistas.add(c)
            if not Path(c.rstrip("/")).exists():
                problemas.append(f"no existe {c}")
    if not vistas:
        return False, "el README no cita ningun archivo del proyecto"
    if problemas:
        return False, "; ".join(sorted(set(problemas)))
    return True, f"{len(vistas)} rutas citadas, todas existen"


def puertos(texto: str) -> tuple[bool, str]:
    compose = Path("compose.yaml").read_text(encoding="utf-8")
    reales = set(re.findall(r'"(\d+):\d+"', compose))
    citados = set(re.findall(r"127\.0\.0\.1:(\d+)", texto))
    problemas = []
    for p in sorted(reales - citados):
        problemas.append(f"el puerto {p} de compose.yaml no esta")
    for p in sorted(citados - reales):
        problemas.append(f"el README usa {p} y compose.yaml no")
    if problemas:
        return False, "; ".join(problemas)
    return True, "puertos del README: " + ", ".join(sorted(reales))


def sin_secretos(texto: str) -> tuple[bool, str]:
    hallazgos = []
    for n, linea in enumerate(texto.splitlines(), start=1):
        if buscar_secretos.CLAVE_GOOGLE.search(linea):
            hallazgos.append(f"linea {n}: clave")
        if buscar_secretos.ASIGNACION.search(linea):
            hallazgos.append(f"linea {n}: valor de secreto")
    if hallazgos:
        return False, "; ".join(hallazgos)
    return True, "ninguna clave ni valor de secreto"


def version_de_python(texto: str) -> tuple[bool, str]:
    docker = Path("Dockerfile").read_text(encoding="utf-8")
    imagen = re.search(r"FROM python:(\d+\.\d+)", docker).group(1)
    citada = re.findall(r"Python (\d+\.\d+)", texto)
    if imagen not in citada:
        dice = ", ".join(citada) or "ninguna"
        return False, f"la imagen usa {imagen}; el README dice {dice}"
    return True, f"el README y la imagen coinciden: Python {imagen}"


def pruebas_ejecutan(texto: str) -> tuple[bool, str]:
    if "python -m pytest -q" not in texto:
        return False, "el README no dice como ejecutar las pruebas"
    r = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-x", "tests/parciales/test_config.py"],
        capture_output=True,
        text=True,
    )
    if r.returncode != 0:
        return False, f"pytest fallo con codigo {r.returncode}"
    return True, "el comando de pruebas del README termina bien"


def main() -> int:
    texto = README.read_text(encoding="utf-8")
    comprobaciones = [
        ("README-1", "secciones", secciones_presentes(texto)),
        ("README-2", "variables", variables(texto)),
        ("README-3", "comandos", comandos_validos(texto)),
        ("README-4", "rutas", rutas_validas(texto)),
        ("README-5", "puertos", puertos(texto)),
        ("README-6", "secretos", sin_secretos(texto)),
        ("README-7", "version de Python", version_de_python(texto)),
        ("README-8", "pruebas", pruebas_ejecutan(texto)),
    ]
    cumplidas = 0
    for id_, nombre, (ok, evidencia) in comprobaciones:
        cumplidas += 1 if ok else 0
        print(f"{'PASA ' if ok else 'FALLA'} {id_} {nombre} -> {evidencia}")
    print(f"\n{cumplidas} de {len(comprobaciones)} comprobaciones cumplidas")
    return 0 if cumplidas == len(comprobaciones) else 1


if __name__ == "__main__":
    sys.exit(main())
