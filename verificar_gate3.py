"""Calcula el puntaje del Gate 3 ejecutando todas las evidencias del proyecto (Unidad 3.7).

Uso:
    python verificar_gate3.py                # sin Docker: resultado provisional
    python verificar_gate3.py --con-docker   # incluye las fuentes en contenedores
    python verificar_gate3.py --escribir     # guarda docs/gate3.md
"""

from __future__ import annotations

import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import textwrap

from rubrica_gate3 import CRITERIOS, ENTREGABLES, NO_COMPENSABLES, UMBRAL

INFORME = Path("docs/gate3.md")
TOPE_DE_UNA_FUENTE = 300
PY = sys.executable
IA = [
    "tests/parciales/" + n
    for n in (
        "test_cadena.py",
        "test_fundamentacion.py",
        "test_modelo.py",
        "test_respaldo.py",
        "test_recuperar.py",
        "test_prompt.py",
        "test_seguridad.py",
    )
]

FUENTES = {
    "ficha": ([PY, "verificar_ficha_completa.py"], False),
    "decisiones": ([PY, "verificar_decisiones.py"], False),
    "frio": ([PY, "probar_en_frio.py"], False),
    "demo": ([PY, "ensayo_demo.py"], False),
    "respaldo": ([PY, "ensayo_demo.py", "--comprobar"], False),
    "mitigaciones": ([PY, "verificar_mitigaciones.py"], False),
    "ia": ([PY, "-m", "pytest", "-q", *IA], False),
    "servicio": ([PY, "verificar_servicio.py"], False),
    "api_md": ([PY, "generar_api_md.py", "--comprobar"], False),
    "dockerfile": ([PY, "verificar_dockerfile.py"], False),
    "compose": ([PY, "verificar_entrega.py"], False),
    "pytest": ([PY, "-m", "pytest", "-q"], False),
    "matriz": ([PY, "verificar_matriz.py"], False),
    "parciales": ([PY, "verificar_parciales.py"], False),
    "riesgos": ([PY, "verificar_riesgos.py"], False),
    "secretos": ([PY, "buscar_secretos.py"], False),
    "readme": ([PY, "verificar_readme.py"], False),
    "transferencia": ([PY, "verificar_transferencia.py"], False),
    "guion": ([PY, "medir_guion.py"], False),
    "stack": ([PY, "verificar_stack.py"], True),
    "ejecucion": ([PY, "verificar_ejecucion.py"], True),
    "registro": ([PY, "verificar_registro.py"], True),
}

LIMITES_DEL_INFORME = [
    "Calidad visual y exposición oral: los verificadores validan la estructura del guion (docs/defensa.md) y su tabla de láminas, pero no evalúan el diseño de docs/presentacion_gate3.pdf, la claridad al exponer ni el ritmo real frente al jurado.",
    "Tiempos reales en vivo: la duración de la presentación es una referencia aproximada y el ensayo cronometrado (ensayo_demo.py) no contempla cambios de ventana, pausas de explicación ni preguntas imprevistas.",
    "Comportamiento bajo API externa en producción: la batería automatizada corre en modo simulado (MODELO=simulado) para ser repetible sin red, por lo que no mide latencia, disponibilidad ni límites de cuota de Gemini en tiempo real.",
    "Rendimiento predictivo de modelos entrenados: ModelLab AI se acota a perfilado determinista, recomendación con citas y preparación ETL; no entrena ni evalúa modelos de machine learning en producción.",
    "Validación humana y criterio del jurado: el puntaje refleja la rúbrica automatizada local y queda sujeto a la confirmación del evaluador durante la defensa (ver sección anterior).",
]

LIMITE_SIN_DOCKER = (
    "Ejecución en contenedores: al correrse en modo sin Docker, quedan omitidas "
    "las comprobaciones de compose.yaml y de los contenedores activos."
)

CUMPLIDAS = re.compile(r"(\d+) de (\d+) (?:comprobaciones|reglas|pasos)")


def cifras_de_pytest(salida: str) -> tuple[int, int]:
    cuentas = {}
    for clave in ("passed", "failed", "error"):
        hallados = re.findall(rf"(\d+) {clave}", salida)
        cuentas[clave] = sum(int(n) for n in hallados)
    return cuentas["passed"], sum(cuentas.values())


def leer_cifras(
    salida: str, codigo: int, es_pytest: bool = False
) -> tuple[int, int]:
    if es_pytest:
        cumplidas, total = cifras_de_pytest(salida)
        if total:
            return cumplidas, total
    vistas = CUMPLIDAS.findall(salida)
    if vistas:
        cumplidas, total = map(int, vistas[-1])
        if codigo != 0 and cumplidas == total:
            total += 1
        return cumplidas, total
    return (1, 1) if codigo == 0 else (0, 1)


def primera_causa(salida: str, codigo: int) -> str:
    lineas = salida.splitlines()
    for i, linea in enumerate(lineas):
        if linea.startswith(("FALLA", "FAILED")):
            causa = [linea.split(" ", 1)[1].strip()]
            for siguiente in lineas[i + 1 :]:
                if not siguiente.startswith("      "):
                    break
                causa.append(siguiente.strip())
            return " ".join(causa)
    utiles = [ln.strip() for ln in lineas if ln.strip()]
    return utiles[-1] if codigo != 0 and utiles else ""


def correr_fuente(nombre: str) -> tuple[int, int, str]:
    orden, _ = FUENTES[nombre]
    try:
        r = subprocess.run(
            orden,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env={**os.environ, "PYTHONUTF8": "1"},
            timeout=TOPE_DE_UNA_FUENTE,
        )
    except subprocess.TimeoutExpired:
        return 0, 1, f"tardo mas de {TOPE_DE_UNA_FUENTE} s"
    salida = r.stdout + "\n" + r.stderr
    cumplidas, total = leer_cifras(salida, r.returncode, "pytest" in orden)
    causa = primera_causa(salida, r.returncode)
    return cumplidas, total, causa if cumplidas != total else ""


def puntuar(resultados: dict[str, tuple[int, int]]) -> list[tuple[dict, float, str]]:
    filas = []
    for c in CRITERIOS:
        usadas = [f for f in c["fuentes"] if f in resultados]
        if not usadas:
            filas.append((c, 0.0, "sin evidencia"))
            continue
        fracciones = [resultados[f][0] / resultados[f][1] for f in usadas]
        puntos = c["peso"] * sum(fracciones) / len(fracciones)
        evidencia = ", ".join(
            f"{f} {resultados[f][0]}/{resultados[f][1]}" for f in usadas
        )
        filas.append((c, puntos, evidencia))
    return filas


def no_compensables_que_fallan(
    resultados: dict[str, tuple[int, int]]
) -> list[tuple[dict, str]]:
    fallan = []
    for nc in NO_COMPENSABLES:
        if not nc["fuentes"]:
            continue
        usadas = [f for f in nc["fuentes"] if f in resultados]
        rotas = [f for f in usadas if resultados[f][0] != resultados[f][1]]
        if not usadas:
            fallan.append((nc, "sin evidencia"))
        elif rotas:
            fallan.append((nc, "falla " + ", ".join(rotas)))
    return fallan


def decidir(
    puntaje: float, fallan: list, omitidas: list[str]
) -> tuple[str, str]:
    if fallan:
        return "NO APRUEBA", "un criterio no compensable falla"
    if puntaje < UMBRAL:
        return "NO APRUEBA", f"el puntaje no llega a {UMBRAL}"
    if omitidas:
        return (
            "PROVISIONAL",
            "faltan las comprobaciones con Docker: " + ", ".join(omitidas),
        )
    return "APRUEBA", f"puntaje de al menos {UMBRAL} y nada que falle"


def nota(puntaje: float) -> float:
    if puntaje < UMBRAL:
        return 1.0 + 3.0 * puntaje / UMBRAL
    return 4.0 + 3.0 * (puntaje - UMBRAL) / (100 - UMBRAL)


def confirma_el_evaluador() -> list[tuple[str, str]]:
    return [
        (nc["id"], nc["evaluador"])
        for nc in NO_COMPENSABLES
        if "evaluador" in nc
    ]


def entregables_que_faltan() -> list[tuple[str, list[str]]]:
    faltan = []
    for nombre, archivos in ENTREGABLES:
        ausentes = [a for a in archivos if not Path(a).is_file()]
        if ausentes:
            faltan.append((nombre, ausentes))
    return faltan


def huella(resultados: dict[str, tuple[int, int]]) -> str:
    texto = json.dumps(resultados, sort_keys=True)
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()[:12]


def informe(
    modo: str,
    resultados: dict[str, tuple[int, int]],
    filas: list[tuple[dict, float, str]],
    puntaje: float,
    fallan: list[tuple[dict, str]],
    veredicto: tuple[str, str],
) -> str:
    rotos = {nc["id"]: motivo for nc, motivo in fallan}
    lineas = [
        "# Informe del Gate 3",
        "",
        f"Fecha: {datetime.date.today().isoformat()}",
        f"Modo: {modo}",
        f"Huella de la evidencia: {huella(resultados)}",
        f"Puntaje: {puntaje:.1f} de 100 (umbral {UMBRAL})",
        f"Nota: {nota(puntaje):.1f} (escala 1 a 7; {UMBRAL} puntos dan 4.0)",
        f"Resultado: {veredicto[0]}",
        "",
        "## Criterios",
        "",
        "| ID | Criterio | Peso | Puntos | Evidencia |",
        "|----|----------|------|--------|-----------|",
    ]
    for c, puntos, evidencia in filas:
        lineas.append(
            f"| {c['id']} | {c['nombre']} | {c['peso']} | "
            f"{puntos:.1f} | {evidencia} |"
        )
    lineas += [
        "",
        "## No compensables",
        "",
        "| ID | Criterio | Estado |",
        "|----|----------|--------|",
    ]
    for nc in NO_COMPENSABLES:
        base = "cumple" if nc["fuentes"] else "lo confirma el evaluador"
        estado = rotos.get(nc["id"], base)
        lineas.append(f"| {nc['id']} | {nc['nombre']} | {estado} |")
    lineas += [
        "",
        "## Lo que confirma el evaluador",
        "",
        "| ID | Qué confirma |",
        "|----|--------------|",
    ]
    for id_, que in confirma_el_evaluador():
        lineas.append(f"| {id_} | {que} |")
    lineas += [
        "",
        "## Entregables",
        "",
        "| Entregable | Archivos |",
        "|------------|----------|",
    ]
    for nombre, archivos in ENTREGABLES:
        lineas.append(f"| {nombre} | {', '.join(archivos)} |")
    lineas += ["", "## Lo que este informe no demuestra", ""]
    limites = list(LIMITES_DEL_INFORME)
    if modo != "con Docker":
        limites.append(LIMITE_SIN_DOCKER)
    lineas += [f"- {limite}" for limite in limites]
    return "\n".join(lineas) + "\n"


def imprimir(marca: str, nombre: str, detalle: str) -> None:
    linea = f"{marca} {nombre} {detalle}"
    print(textwrap.fill(linea, 78, subsequent_indent="      "))


def bajar() -> None:
    subprocess.run(
        ["docker", "compose", "down"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def levantar() -> str:
    r = subprocess.run(
        [
            "docker",
            "compose",
            "up",
            "-d",
            "--build",
            "--wait",
            "--wait-timeout",
            "180",
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if r.returncode == 0:
        return ""
    lineas = [x for x in (r.stdout + r.stderr).splitlines() if x.strip()]
    return lineas[-1][:150] if lineas else "sin mensaje"


def correr_todas(con_docker: bool) -> tuple[dict[str, tuple[int, int]], list[str]]:
    resultados: dict[str, tuple[int, int]] = {}
    omitidas: list[str] = []
    if con_docker:
        bajar()
    try:
        _correr(con_docker, resultados, omitidas)
    finally:
        if con_docker:
            bajar()
    return resultados, omitidas


def _correr(
    con_docker: bool,
    resultados: dict[str, tuple[int, int]],
    omitidas: list[str],
) -> None:
    for nombre, (_, docker) in FUENTES.items():
        if docker and not con_docker:
            omitidas.append(nombre)
            imprimir("OMITE", nombre, "-> requiere Docker")
            continue
        cumplidas, total, causa = correr_fuente(nombre)
        resultados[nombre] = (cumplidas, total)
        marca = "PASA " if cumplidas == total else "FALLA"
        detalle = f"-> {cumplidas} de {total}"
        if causa:
            detalle += f": {causa}"
        imprimir(marca, nombre, detalle)
        if con_docker and nombre == "stack":
            causa = levantar()
            if causa:
                imprimir("FALLA", "levantar", "-> " + causa)


def main(argumentos: list[str]) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    con_docker = "--con-docker" in argumentos
    faltan = entregables_que_faltan()
    if faltan:
        for nombre, ausentes in faltan:
            imprimir("FALTA", nombre, "-> " + ", ".join(ausentes))
        print(
            f"\n{len(faltan)} de {len(ENTREGABLES)} entregables "
            "incompletos: no hay nada que evaluar"
        )
        return 1
    resultados, omitidas = correr_todas(con_docker)
    filas = puntuar(resultados)
    puntaje = sum(p for _, p, _ in filas)
    print()
    for c, puntos, _ in filas:
        print(f"{c['id']} {c['nombre']:<42} {puntos:>4.1f} / {c['peso']}")
    print(f"\nPuntaje: {puntaje:.1f} de 100 (umbral {UMBRAL})")
    print(f"Nota: {nota(puntaje):.1f} (escala 1 a 7; {UMBRAL} puntos dan 4.0)")
    fallan = no_compensables_que_fallan(resultados)
    rotos = {nc["id"]: motivo for nc, motivo in fallan}
    for nc in NO_COMPENSABLES:
        if not nc["fuentes"]:
            continue
        motivo = rotos.get(nc["id"])
        detalle = nc["nombre"] + (f" -> {motivo}" if motivo else "")
        imprimir("FALLA" if motivo else "PASA ", nc["id"], detalle)
    for id_, que in confirma_el_evaluador():
        imprimir("EVALUA", id_, "-> " + que)
    veredicto = decidir(puntaje, fallan, omitidas)
    print()
    imprimir("Resultado:", veredicto[0], f"({veredicto[1]})")
    if "--escribir" in argumentos:
        modo = "con Docker" if con_docker else "sin Docker"
        texto = informe(modo, resultados, filas, puntaje, fallan, veredicto)
        INFORME.parent.mkdir(parents=True, exist_ok=True)
        INFORME.write_text(texto, encoding="utf-8")
        print(f"escrito {INFORME}")
    return {"APRUEBA": 0, "PROVISIONAL": 2}.get(veredicto[0], 1)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
