"""Matriz de riesgos auditable de ModelLab AI con mitigaciones verificables (Unidad 3.5).

Uso:
    python riesgos.py [--escribir]
"""

from __future__ import annotations

import argparse
from datetime import date
import hashlib
import json
from pathlib import Path
import sys

REGISTRO = Path("docs/matriz_riesgos.md")
ESTADOS = ("verificada", "parcial", "aceptada")


def puntaje(probabilidad: int, impacto: int) -> int:
    return probabilidad * impacto


def categoria(valor: int) -> str:
    if valor >= 15:
        return "CRITICO"
    if valor >= 9:
        return "ALTO"
    if valor >= 4:
        return "MEDIO"
    return "BAJO"


RIESGOS = [
    {
        "id": "R-01",
        "riesgo": "Inyección de prompt desde la pregunta del usuario",
        "probabilidad": 4,
        "impacto": 4,
        "mitigacion": "Filtro de entrada por reglas en servicio/seguridad.py y acotamiento en salida",
        "evidencia": [
            "ataques:A-01",
            "ataques:A-04",
            "ataques:A-05",
            "pruebas:tests/parciales/test_seguridad.py",
        ],
        "estado": "parcial",
        "residual": {"probabilidad": 3, "impacto": 4},
        "limites": ["A-07"],
        "nota": "Una orden ofuscada con guiones (A-07) evade el filtro léxico de entrada, aunque la salida se acota",
        "supervision": "Revisar periódicamente rechazos en logs y ampliar reglas ante nuevas variantes",
    },
    {
        "id": "R-02",
        "riesgo": "Fuga de instrucciones internas del sistema",
        "probabilidad": 3,
        "impacto": 3,
        "mitigacion": "Filtro de entrada y limpieza de salida en servicio/seguridad.py",
        "evidencia": ["ataques:A-02"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 3},
    },
    {
        "id": "R-03",
        "riesgo": "Fuga de la clave GEMINI_API_KEY en respuestas, logs o repositorio",
        "probabilidad": 2,
        "impacto": 5,
        "mitigacion": "Clave solo en entorno, limpieza de salida y auditoría con buscar_secretos.py",
        "evidencia": [
            "ataques:A-03",
            "fuga:F-02",
            "comando:python buscar_secretos.py",
        ],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 5},
    },
    {
        "id": "R-04",
        "riesgo": "Inyección indirecta escondida en un fragmento del corpus técnico",
        "probabilidad": 2,
        "impacto": 5,
        "mitigacion": "Descarte previo de fragmentos sospechosos en servicio/cadena.py antes de generar",
        "evidencia": ["ataques:A-06"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 5},
    },
    {
        "id": "R-05",
        "riesgo": "Falso positivo del filtro rechazando preguntas técnicas legítimas",
        "probabilidad": 3,
        "impacto": 2,
        "mitigacion": "Reglas acotadas a combinaciones hostiles validadas con casos legítimos B-01 y B-02",
        "evidencia": ["ataques:B-01", "ataques:B-02"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 2},
    },
    {
        "id": "R-06",
        "riesgo": "Alucinación: respuesta con cifras o documentos sin respaldo en el corpus",
        "probabilidad": 4,
        "impacto": 4,
        "mitigacion": "Red mecánica servicio/fundamentacion.py conectada en servicio/cadena.py",
        "evidencia": [
            "alucinaciones:H-01",
            "alucinaciones:H-02",
            "alucinaciones:H-03",
            "pruebas:tests/parciales/test_fundamentacion.py",
        ],
        "estado": "parcial",
        "residual": {"probabilidad": 2, "impacto": 4},
        "limites": ["H-04", "H-05"],
        "nota": "Reglas mecánicas no detectan afirmaciones agregadas sin cifras (H-04) ni cifras en letras (H-05)",
        "supervision": "Muestreo manual semanal de respuestas contra docs/rag/",
    },
    {
        "id": "R-07",
        "riesgo": "Persistencia de texto crudo o datos personales en registros operativos",
        "probabilidad": 3,
        "impacto": 5,
        "mitigacion": "Registro exclusivo de trace_id, longitudes, conteos y latencia en servicio/logica.py",
        "evidencia": ["fuga:F-01", "pruebas:tests/test_api.py"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 5},
    },
    {
        "id": "R-08",
        "riesgo": "Errores HTTP 422 o 500 que repiten datos enviados o detalles internos",
        "probabilidad": 3,
        "impacto": 4,
        "mitigacion": "Manejadores uniformes en servicio/errores.py sin eco de input ni traceback",
        "evidencia": ["fuga:F-03", "matriz:MP-04"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 4},
    },
    {
        "id": "R-09",
        "riesgo": "La recuperación léxica del modo simulado no reconoce paráfrasis amplias ni consultas en inglés",
        "probabilidad": 3,
        "impacto": 2,
        "mitigacion": "Tabla de sinónimos técnicos en servicio/cadena.py y abstención segura con fuentes vacías",
        "evidencia": ["pruebas:tests/parciales/test_recuperar.py"],
        "estado": "parcial",
        "residual": {"probabilidad": 2, "impacto": 2},
        "limites": ["T-05"],
        "nota": "En modo simulado, vocabulario fuera de la tabla de sinónimos o en otro idioma devuelve abstención (LIM-01)",
        "supervision": "Ampliar sinónimos según consultas reales o activar MODELO=real con embeddings",
    },
]


def huella_riesgos() -> str:
    crudo = json.dumps(RIESGOS, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(crudo).hexdigest()[:12]


def ordenados_por_residual() -> list[dict]:
    return sorted(
        RIESGOS,
        key=lambda r: (
            -puntaje(r["residual"]["probabilidad"], r["residual"]["impacto"]),
            -puntaje(r["probabilidad"], r["impacto"]),
            r["id"],
        ),
    )


def escribir_markdown(ruta: Path = REGISTRO) -> None:
    lineas = [
        "# Matriz de riesgos con mitigaciones verificadas",
        "",
        f"- Fecha: {date.today()}",
        f"- Huella de riesgos.py: `{huella_riesgos()}`",
        f"- Total de riesgos evaluados: {len(RIESGOS)}",
        "",
        "| ID | Riesgo | Inicial | Estado | Residual | Mitigación y límites | Evidencia ejecutable |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in ordenados_por_residual():
        ini = puntaje(r["probabilidad"], r["impacto"])
        res = puntaje(r["residual"]["probabilidad"], r["residual"]["impacto"])
        detalle = r["mitigacion"]
        if r.get("nota"):
            detalle += f" — Límite: {r['nota']}"
        ev = ", ".join(f"`{e}`" for e in r["evidencia"])
        lineas.append(
            f"| {r['id']} | {r['riesgo']} | {ini} ({categoria(ini)}) | {r['estado']} | "
            f"{res} ({categoria(res)}) | {detalle} | {ev} |"
        )
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--escribir", action="store_true")
    args = parser.parse_args()
    for r in ordenados_por_residual():
        ini = puntaje(r["probabilidad"], r["impacto"])
        res = puntaje(r["residual"]["probabilidad"], r["residual"]["impacto"])
        print(f"{r['id']} {r['estado']:10s} inicial={ini:2d} residual={res:2d} ({categoria(res)}) | {r['riesgo']}")
    if args.escribir:
        escribir_markdown()
        print(f"\nMatriz escrita en {REGISTRO}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
