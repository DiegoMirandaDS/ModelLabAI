"""Reglas mecanicas de fundamentacion sobre la salida generada.

Detecta respuestas sin fragmentos de respaldo, cifras en digitos ausentes del apoyo
y nombres de documento no recuperados. No detecta afirmaciones agregadas sin cifras
ni cifras escritas con letras (limitaciones declaradas).
"""

from __future__ import annotations

import re

CIFRAS = re.compile(r"\d+")
DOCUMENTOS = re.compile(r"[\w\-]+\.(?:pdf|docx?|txt|md)", re.I)
INDICE_CITA = re.compile(r"\[\d+\]")


def problemas_de_respaldo(
    respuesta: str,
    fragmentos: list[dict[str, str]],
    sin_informacion: str,
) -> list[tuple[str, str]]:
    """Devuelve lista de (codigo, detalle); vacia si la respuesta esta respaldada."""
    problemas: list[tuple[str, str]] = []
    if not fragmentos and respuesta.strip() != sin_informacion:
        problemas.append(("sin_respaldo", "responde sin ningun fragmento"))

    apoyo = " ".join(f["texto"] for f in fragmentos)
    cifras_apoyo = set(CIFRAS.findall(apoyo))
    texto_sin_citas = INDICE_CITA.sub("", respuesta)
    sin_nombres = DOCUMENTOS.sub("", texto_sin_citas)
    for cifra in dict.fromkeys(CIFRAS.findall(sin_nombres)):
        if cifra not in cifras_apoyo:
            problemas.append(("cifra_inventada", f"{cifra} no esta en el apoyo"))

    fuentes_completas = {f["fuente"] for f in fragmentos}
    fuentes_archivo = {f["fuente"].split("#", 1)[0] for f in fragmentos}
    permitidos = fuentes_completas | fuentes_archivo
    for nombre in dict.fromkeys(DOCUMENTOS.findall(respuesta)):
        if nombre not in permitidos:
            problemas.append(("fuente_inventada", f"{nombre} no se recupero"))
    return problemas
