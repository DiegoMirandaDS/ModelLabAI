"""Verifica seis reglas sobre riesgos.py y docs/matriz_riesgos.md ejecutando cada evidencia."""

from __future__ import annotations

from pathlib import Path
import re
import subprocess
import sys

from ejecutar_matriz import correr_matriz
from matriz_pruebas import MATRIZ
from riesgos import ESTADOS, REGISTRO, RIESGOS, huella_riesgos, puntaje
from verificar_mitigaciones import evaluar_todo

MINIMO_RIESGOS = 6


def estructura_y_cantidad() -> tuple[bool, str]:
    problemas = []
    if len(RIESGOS) < MINIMO_RIESGOS:
        problemas.append(f"hay {len(RIESGOS)} riesgos y se piden {MINIMO_RIESGOS}")
    ids = [r["id"] for r in RIESGOS]
    if len(set(ids)) != len(ids):
        problemas.append("hay IDs repetidos")
    for r in RIESGOS:
        if r.get("estado") not in ESTADOS:
            problemas.append(f"{r['id']}: estado invalido {r.get('estado')!r}")
        if not r.get("evidencia"):
            problemas.append(f"{r['id']}: sin evidencia ejecutable")
        if r.get("estado") == "parcial" and not (r.get("limites") and r.get("nota")):
            problemas.append(f"{r['id']}: parcial sin limites/nota")
    if problemas:
        return False, "; ".join(problemas)
    return True, f"{len(RIESGOS)} riesgos completos"


def residuales_coherentes() -> tuple[bool, str]:
    problemas = []
    for r in RIESGOS:
        ini = puntaje(r["probabilidad"], r["impacto"])
        res = puntaje(r["residual"]["probabilidad"], r["residual"]["impacto"])
        if res > ini:
            problemas.append(f"{r['id']}: residual {res} mayor que inicial {ini}")
        if r["estado"] == "verificada" and res >= ini:
            problemas.append(f"{r['id']}: verificada sin reduccion de riesgo")
    if problemas:
        return False, "; ".join(problemas)
    return True, "todos los puntajes residuales son coherentes"


def evidencias_ejecutables() -> tuple[bool, str]:
    mitig_map = {cid: estado for estado, cid, _, _ in evaluar_todo()}
    matriz_map = {r["id"]: (not r["motivos"]) for r in correr_matriz(MATRIZ)}
    fallos = []
    verificadas = 0

    for r in RIESGOS:
        for ev in r["evidencia"]:
            tipo, _, objetivo = ev.partition(":")
            if tipo in ("ataques", "fuga", "alucinaciones"):
                est = mitig_map.get(objetivo)
                if est not in ("PASA", "LIMITE"):
                    fallos.append(f"{r['id']}->{ev} ({est})")
                else:
                    verificadas += 1
            elif tipo == "matriz":
                if not matriz_map.get(objetivo):
                    fallos.append(f"{r['id']}->{ev} (falla)")
                else:
                    verificadas += 1
            elif tipo == "pruebas":
                proc = subprocess.run(
                    [sys.executable, "-m", "pytest", objetivo, "-q", "--tb=no"],
                    capture_output=True,
                    text=True,
                )
                if proc.returncode != 0:
                    fallos.append(f"{r['id']}->{ev} (pytest fallo)")
                else:
                    verificadas += 1
            elif tipo == "comando":
                partes = objetivo.split()
                if partes and partes[0] == "python":
                    partes[0] = sys.executable
                proc = subprocess.run(partes, capture_output=True, text=True)
                if proc.returncode != 0:
                    fallos.append(f"{r['id']}->{ev} (rc={proc.returncode})")
                else:
                    verificadas += 1
            else:
                fallos.append(f"{r['id']}->{ev} (tipo desconocido)")
    if fallos:
        return False, "; ".join(fallos[:4])
    return True, f"{verificadas} evidencias ejecutadas en verde"


def limites_declarados() -> tuple[bool, str]:
    mitig_limites = {cid for estado, cid, _, _ in evaluar_todo() if estado == "LIMITE"}
    en_riesgos = {lim for r in RIESGOS for lim in r.get("limites", [])}
    faltan = sorted(mitig_limites - en_riesgos)
    if faltan:
        return False, f"limitaciones sin reflejar en riesgos.py: {faltan}"
    return True, f"limitaciones declaradas cubiertas: {sorted(mitig_limites)}"


def documento_actualizado() -> tuple[bool, str]:
    if not REGISTRO.exists():
        return False, f"no existe {REGISTRO} (ejecuta python riesgos.py --escribir)"
    texto = REGISTRO.read_text(encoding="utf-8")
    m = re.search(r"Huella de riesgos\.py: `([0-9a-f]+)`", texto)
    actual = huella_riesgos()
    if not m or m.group(1) != actual:
        return False, f"docs/matriz_riesgos.md desactualizado (actual {actual})"
    return True, f"huella vigente {actual}"


def alucinaciones_registradas() -> tuple[bool, str]:
    ruta = Path("docs/registro_alucinaciones.md")
    if not ruta.exists():
        return False, "no existe docs/registro_alucinaciones.md"
    texto = ruta.read_text(encoding="utf-8")
    if "H-01" not in texto or "H-05" not in texto:
        return False, "docs/registro_alucinaciones.md incompleto"
    return True, "docs/registro_alucinaciones.md presente con sondas H-01 a H-05"


COMPROBACIONES = [
    ("RIE-1", "estructura y minimo de 6 riesgos", estructura_y_cantidad),
    ("RIE-2", "puntajes residuales coherentes", residuales_coherentes),
    ("RIE-3", "todas las evidencias se ejecutan y pasan", evidencias_ejecutables),
    ("RIE-4", "limitaciones declaradas trazadas", limites_declarados),
    ("RIE-5", "docs/matriz_riesgos.md vigente", documento_actualizado),
    ("RIE-6", "registro de alucinaciones presente", alucinaciones_registradas),
]


def ejecutar() -> bool:
    cumplidas = 0
    for id_, descripcion, prueba in COMPROBACIONES:
        try:
            ok, evidencia = prueba()
        except Exception as error:  # noqa: BLE001
            ok, evidencia = False, f"error: {error!r}"
        estado = "PASA " if ok else "FALLA"
        print(f"{estado} {id_} {descripcion} -> {evidencia}")
        cumplidas += 1 if ok else 0
    print(f"\n{cumplidas} de {len(COMPROBACIONES)} comprobaciones cumplidas")
    return cumplidas == len(COMPROBACIONES)


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)
