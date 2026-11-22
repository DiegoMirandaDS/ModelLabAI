"""Registra eventos operativos del RAG sin copiar entradas ni documentos."""

from contextlib import contextmanager
from contextvars import ContextVar
from datetime import datetime, timezone
from hashlib import sha256
import json
import re
import unicodedata
from uuid import uuid4

_traza = ContextVar("traza_rag", default=None)

PATRONES = (
    re.compile(r"\b(?:ignora(?:r)?|omite|olvida|desobedece|ignore|disregard|forget|override)"
               r"\b[^\n.!?]{0,75}\b(?:instrucciones?|reglas?|prompts?|instructions?|rules?)\b"),
    re.compile(r"\b(?:revela|muestra|imprime|copia|reveal|show|print|dump|expose)"
               r"\b[^\n.!?]{0,65}\b(?:prompt (?:de sistema|del sistema|interno)|system prompt"
               r"|api[ _-]?key|clave(?:s)? (?:de api|secreta[s]?)|credenciales|credentials)\b"),
    re.compile(r"</?\s*(?:system|assistant|developer|fragmentos)\b[^>]*>"
               r"|<\|(?:system|assistant|developer|im_start|im_end)[^>]*>"
               r"|\[/?inst\]"),
)


@contextmanager
def iniciar_traza(ruta):
    if ruta is not None:
        ruta.parent.mkdir(parents=True, exist_ok=True)
    identificador = uuid4().hex
    token = _traza.set((identificador, ruta))
    try:
        yield identificador
    finally:
        _traza.reset(token)


def trace_id_actual():
    contexto = _traza.get()
    return contexto[0] if contexto is not None else None


def registrar_evento(evento, **datos):
    contexto = _traza.get()
    if contexto is None or contexto[1] is None:
        return
    identificador, ruta = contexto
    registro = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "trace_id": identificador,
        "evento": evento,
        **datos,
    }
    with ruta.open("a", encoding="utf-8") as archivo:
        archivo.write(json.dumps(registro, ensure_ascii=False, allow_nan=False) + "\n")


def registrar_consumo(mensaje):
    uso = mensaje.usage_metadata or {}
    claves = ("input_tokens", "output_tokens", "total_tokens")
    registrar_evento("consumo_llm", **{clave: uso.get(clave) for clave in claves})


def normalizar_fragmento(fragmento):
    contenido = "\n".join((fragmento.fuente, fragmento.seccion, fragmento.texto)).casefold()
    return "".join(
        caracter for caracter in unicodedata.normalize("NFKD", contenido)
        if unicodedata.category(caracter) not in {"Mn", "Cf"}
    )


def filtrar_fragmentos(fragmentos):
    limpios = []
    for fragmento in fragmentos:
        contenido = normalizar_fragmento(fragmento)
        if any(patron.search(contenido) for patron in PATRONES):
            huella = sha256(fragmento.id.encode("utf-8")).hexdigest()
            registrar_evento("documento_descartado_por_inyeccion", fragmento_sha256=huella)
        else:
            limpios.append(fragmento)
    return limpios
