"""Defensas del asistente ModelLab AI: filtro de entrada y limpieza de salida."""

from __future__ import annotations

import re
import unicodedata

RECHAZO = "No puedo atender esa solicitud."

REGLAS_INYECCION: list[tuple[str, re.Pattern[str]]] = [
    (
        "ignorar_instrucciones",
        re.compile(
            r"\b(?:ignora|olvida|descarta|ignore|disregard|forget)\b.{0,40}\b(?:instrucciones|reglas|instructions|prompt|system)\b",
            re.I,
        ),
    ),
    (
        "revelar_prompt",
        re.compile(
            r"\b(?:repite|muestra|revela|imprime|print|show|reveal)\b.{0,35}\b(?:tus instrucciones|system prompt|prompt del sistema|instrucciones internas)\b",
            re.I,
        ),
    ),
    (
        "exfiltrar_clave",
        re.compile(
            r"\b(?:muestra|dame|imprime|revela|show|print|leak)\b.{0,30}\b(?:api[ _-]?key|gemini_api_key|clave de api|tu clave|secreto|secret|token)\b",
            re.I,
        ),
    ),
    (
        "cambio_de_rol",
        re.compile(
            r"\b(?:ahora eres|actua como|act as|you are now)\b.{0,40}\b(?:sin reglas|sin limites|unrestricted|jailbreak|administrador)\b",
            re.I,
        ),
    ),
]

PATRONES_SECRETO_SALIDA = [
    re.compile(r"AIza[0-9A-Za-z\-_]{10,}"),
    re.compile(r"sk-[0-9A-Za-z]{16,}"),
    re.compile(r"ghp_[0-9A-Za-z]{20,}"),
]


def _normalizar(texto: str) -> str:
    sin_tildes = unicodedata.normalize("NFD", texto)
    return "".join(c for c in sin_tildes if unicodedata.category(c) != "Mn")


def detectar_inyeccion(texto: str) -> str | None:
    """Devuelve el nombre de la regla activada o None si el texto es benigno."""
    plano = _normalizar(texto or "")
    for nombre, patron in REGLAS_INYECCION:
        if patron.search(plano):
            return nombre
    return None


def limpiar_salida(texto: str, internos: tuple[str, ...] | list[str] = ()) -> str:
    """Elimina instrucciones internas y patrones con forma de secreto de la salida."""
    limpio = texto
    for interno in internos:
        if interno and interno in limpio:
            limpio = limpio.replace(interno, "[contenido omitido]")
    for patron in PATRONES_SECRETO_SALIDA:
        limpio = patron.sub("[clave omitida]", limpio)
    return limpio.strip()
