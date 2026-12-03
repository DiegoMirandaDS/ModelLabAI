"""Verifica siete reglas sobre docs/decisiones.md, docs/limitaciones.md, riesgos.py y README.md.

Uso:
    python verificar_decisiones.py
"""

from __future__ import annotations

from pathlib import Path
import re
import sys

from alucinaciones import SONDAS
from ataques import ATAQUES
import riesgos
import transferencia

DECISIONES = Path("docs/decisiones.md")
LIMITACIONES = Path("docs/limitaciones.md")
README = Path("README.md")
CAMPOS = ("Estado", "Contexto", "Decisión", "Alternativas descartadas", "Costo")
MINIMO_DECISIONES = 5
MIN_TEXTO = 30
ID_D = re.compile(r"\bD-\d{2}\b")
ID_L = re.compile(r"LIM-\d{2}")


def leer_decisiones(ruta: Path = DECISIONES) -> dict[str, dict[str, str]]:
    texto = ruta.read_text(encoding="utf-8")
    resultado: dict[str, dict[str, str]] = {}
    partes = re.split(r"^## (D-\d{2}) .*$", texto, flags=re.M)
    for i in range(1, len(partes), 2):
        campos: dict[str, str] = {}
        actual = None
        for linea in partes[i + 1].splitlines():
            m = re.match(r"- \*\*(.+?):\*\* ?(.*)", linea)
            if m:
                actual = m.group(1)
                campos[actual] = m.group(2)
            elif actual and linea.startswith("  "):
                campos[actual] += " " + linea.strip()
        resultado[partes[i]] = campos
    return resultado


def leer_limitaciones(ruta: Path = LIMITACIONES) -> dict[str, dict[str, str]]:
    filas: dict[str, dict[str, str]] = {}
    texto = ruta.read_text(encoding="utf-8")
    for linea in texto.splitlines():
        if not linea.startswith("|"):
            continue
        celdas = [c.strip() for c in linea.strip().strip("|").split("|")]
        if len(celdas) == 6 and ID_L.fullmatch(celdas[0]):
            filas[celdas[0]] = {
                "que": celdas[1],
                "origen": celdas[2],
                "riesgo": celdas[3],
                "efecto": celdas[4],
                "decision": celdas[5],
            }
    return filas


def origenes_declarados() -> set[str]:
    origenes = {f"ataques:{a['id']}" for a in ATAQUES if "limitacion" in a}
    origenes |= {f"alucinaciones:{s['id']}" for s in SONDAS if "decision" in s}
    origenes |= {
        f"transferencia:{o['id']}" for o in transferencia.OBSERVACIONES if o.get("causa") == "producto"
    }
    return origenes


def decisiones_completas(decisiones: dict) -> tuple[bool, str]:
    malos = []
    if len(decisiones) < MINIMO_DECISIONES:
        malos.append(f"hay {len(decisiones)}, se piden {MINIMO_DECISIONES}")
    for id_, campos in decisiones.items():
        faltan = [c for c in CAMPOS if not campos.get(c)]
        if faltan:
            malos.append(f"{id_}: faltan {faltan}")
        elif campos["Estado"] not in ("vigente", "reemplazada"):
            malos.append(f"{id_}: estado {campos['Estado']!r}")
    if malos:
        return False, "; ".join(malos)
    return True, f"{len(decisiones)} decisiones con sus cinco campos"


def costos_y_alternativas(decisiones: dict) -> tuple[bool, str]:
    malos = []
    for id_, campos in decisiones.items():
        for campo in ("Alternativas descartadas", "Costo"):
            if len(campos.get(campo, "")) < MIN_TEXTO:
                malos.append(f"{id_}: '{campo}' demasiado breve")
    if malos:
        return False, "; ".join(malos)
    return True, "todas las decisiones justifican alternativas y costo"


def decisiones_en_readme(decisiones: dict, readme: str) -> tuple[bool, str]:
    vigentes = {i for i, c in decisiones.items() if c.get("Estado") == "vigente"}
    citadas = set(ID_D.findall(readme))
    problemas = []
    for i in sorted(vigentes - citadas):
        problemas.append(f"{i} vigente no figura en README.md")
    for i in sorted(citadas - set(decisiones)):
        problemas.append(f"{i} citada en README.md no existe en docs/decisiones.md")
    if "docs/decisiones.md" not in readme:
        problemas.append("README.md no enlaza docs/decisiones.md")
    if problemas:
        return False, "; ".join(problemas)
    return True, f"README cita las {len(vigentes)} decisiones vigentes"


def limitaciones_cubren_declaradas(limitaciones: dict) -> tuple[bool, str]:
    esperados = origenes_declarados()
    registrados = {f["origen"] for f in limitaciones.values()}
    faltan = sorted(esperados - registrados)
    sobran = sorted(registrados - esperados)
    problemas = []
    if faltan:
        problemas.append(f"limitaciones declaradas sin registrar: {faltan}")
    if sobran:
        problemas.append(f"origenes inexistentes en docs/limitaciones.md: {sobran}")
    if problemas:
        return False, "; ".join(problemas)
    return True, f"{len(registrados)} limitaciones alineadas con el codigo"


def limitaciones_trazadas_a_riesgos(limitaciones: dict) -> tuple[bool, str]:
    ids_riesgos = {r["id"] for r in riesgos.RIESGOS}
    malos = [
        f"{lid}->{f['riesgo']}"
        for lid, f in limitaciones.items()
        if f["riesgo"] not in ids_riesgos
    ]
    if malos:
        return False, f"riesgos inexistentes en riesgos.py: {malos}"
    return True, "cada limitacion apunta a un riesgo real de riesgos.py"


def limitaciones_en_readme(limitaciones: dict, readme: str) -> tuple[bool, str]:
    citadas = set(ID_L.findall(readme))
    esperadas = set(limitaciones)
    problemas = []
    for lid in sorted(esperadas - citadas):
        problemas.append(f"{lid} no figura en README.md")
    if "docs/limitaciones.md" not in readme:
        problemas.append("README.md no enlaza docs/limitaciones.md")
    if problemas:
        return False, "; ".join(problemas)
    return True, f"README cita las {len(esperadas)} limitaciones"


def referencias_cruzadas_validas(decisiones: dict, limitaciones: dict) -> tuple[bool, str]:
    problemas = []
    for did, campos in decisiones.items():
        for lid in ID_L.findall(campos.get("Costo", "")):
            if lid not in limitaciones:
                problemas.append(f"{did} cita {lid} inexistente")
    for lid, fila in limitaciones.items():
        for did in ID_D.findall(fila.get("decision", "")):
            if did not in decisiones:
                problemas.append(f"{lid} cita {did} inexistente")
    if problemas:
        return False, "; ".join(problemas)
    return True, "referencias cruzadas D-NN <-> LIM-NN coherentes"


def main() -> int:
    decisiones = leer_decisiones()
    limitaciones = leer_limitaciones()
    readme = README.read_text(encoding="utf-8")
    comprobaciones = [
        ("DEC-1", "decisiones completas", decisiones_completas(decisiones)),
        ("DEC-2", "alternativas y costos desarrollados", costos_y_alternativas(decisiones)),
        ("DEC-3", "decisiones citadas en README", decisiones_en_readme(decisiones, readme)),
        ("DEC-4", "limitaciones declaradas registradas", limitaciones_cubren_declaradas(limitaciones)),
        ("DEC-5", "limitaciones trazadas a riesgos", limitaciones_trazadas_a_riesgos(limitaciones)),
        ("DEC-6", "limitaciones citadas en README", limitaciones_en_readme(limitaciones, readme)),
        ("DEC-7", "referencias cruzadas D <-> LIM", referencias_cruzadas_validas(decisiones, limitaciones)),
    ]
    cumplidas = 0
    for id_, desc, (ok, ev) in comprobaciones:
        cumplidas += 1 if ok else 0
        print(f"{'PASA ' if ok else 'FALLA'} {id_} {desc} -> {ev}")
    print(f"\n{cumplidas} de {len(comprobaciones)} comprobaciones cumplidas")
    return 0 if cumplidas == len(comprobaciones) else 1


if __name__ == "__main__":
    sys.exit(main())
