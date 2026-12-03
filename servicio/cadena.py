"""Cadena modular RAG de ModelLab AI: recuperar -> construir_prompt -> generar -> empaquetar."""

from __future__ import annotations

from pathlib import Path
import re
import unicodedata
from typing import Any

from servicio.contratos import (
    verificar_empaquetado,
    verificar_fragmentos,
    verificar_prompt,
    verificar_texto_generado,
)
from servicio.modelo import generar_desde_contexto
from servicio.respaldo import SIN_INFORMACION

RAIZ = Path(__file__).resolve().parents[1]
DIR_CORPUS = RAIZ / "docs" / "rag"

STOPWORDS_ES = {
    "a", "al", "algo", "ante", "asi", "como", "con", "contra", "cual", "cuales",
    "cuando", "de", "del", "desde", "donde", "el", "ella", "en", "entre", "es",
    "esa", "ese", "eso", "esta", "este", "esto", "fue", "ha", "hace", "hacer",
    "hay", "la", "las", "le", "les", "lo", "los", "mas", "me", "mi", "no", "o",
    "para", "pero", "por", "porque", "que", "se", "si", "sin", "sobre", "son",
    "su", "sus", "te", "tiene", "un", "una", "unas", "uno", "unos", "y", "ya",
}

SINONIMOS = {
    "faltantes": "nulos",
    "ausentes": "nulos",
    "missing": "nulos",
    "nulo": "nulos",
    "imputar": "imputacion",
    "imputan": "imputacion",
    "duplicado": "duplicados",
    "repetidos": "duplicados",
    "repetidas": "duplicados",
    "desbalanceado": "desbalance",
    "desbalanceada": "desbalance",
    "desbalanceadas": "desbalance",
    "abandono": "churn",
    "abandonos": "churn",
    "metrica": "metricas",
    "particionar": "particion",
    "particiones": "particion",
    "split": "particion",
    "leakage": "fuga",
    "grafico": "graficos",
    "grafica": "graficos",
    "histograma": "graficos",
    "categoricas": "categorias",
    "categorico": "categorias",
    "categoricos": "categorias",
    "numerica": "numericos",
    "numericas": "numericos",
    "numerico": "numericos",
}

_corpus_cache: list[dict[str, Any]] | None = None


def normalizar_texto(texto: str) -> str:
    sin_tildes = unicodedata.normalize("NFD", texto.lower())
    plano = "".join(c for c in sin_tildes if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9_]+", " ", plano).strip()


def tokenizar(texto: str) -> set[str]:
    salida: set[str] = set()
    for tok in normalizar_texto(texto).split():
        if (len(tok) >= 3 or tok.isdigit()) and tok not in STOPWORDS_ES:
            salida.add(SINONIMOS.get(tok, tok))
    return salida


def cargar_corpus(directorio: Path = DIR_CORPUS) -> list[dict[str, Any]]:
    """Carga las secciones Markdown del corpus técnico docs/rag/."""
    global _corpus_cache
    if _corpus_cache is not None and directorio == DIR_CORPUS:
        return _corpus_cache

    secciones: list[dict[str, Any]] = []
    if directorio.exists():
        for archivo in sorted(directorio.glob("*.md")):
            texto = archivo.read_text(encoding="utf-8")
            bloques = re.split(r"(?m)^## ", texto)
            for bloque in bloques[1:]:
                encabezado, _, cuerpo = bloque.partition("\n")
                m = re.search(r"\{#([\w-]+)\}", encabezado)
                ancla = m.group(1) if m else "general"
                titulo = re.sub(r"\s*\{#[\w-]+\}", "", encabezado).strip()
                cuerpo_limpio = re.sub(r"(?m)^Fuentes?:.*$", "", cuerpo).strip()
                referencia = f"{archivo.name}#{ancla}"
                secciones.append(
                    {
                        "fuente": referencia,
                        "archivo": archivo.name,
                        "titulo": titulo,
                        "texto": cuerpo_limpio,
                        "tokens": tokenizar(f"{archivo.stem} {titulo} {cuerpo_limpio}"),
                    }
                )
    if directorio == DIR_CORPUS:
        _corpus_cache = secciones
    return secciones


def recuperar(
    pregunta: str,
    k: int = 2,
    corpus: list[dict[str, Any]] | None = None,
) -> list[dict[str, str]]:
    """Recupera hasta k fragmentos relevantes con contrato {fuente, texto}."""
    tokens_q = tokenizar(pregunta)
    if not tokens_q:
        return []
    fuente_corpus = corpus if corpus is not None else cargar_corpus()
    candidatos: list[tuple[float, dict[str, Any]]] = []
    for sec in fuente_corpus:
        tokens_sec = sec.get("tokens") or tokenizar(
            f"{sec.get('fuente', '')} {sec.get('titulo', '')} {sec.get('texto', '')}"
        )
        solapamiento = tokens_q & tokens_sec
        if not solapamiento:
            continue
        titulo_tokens = tokenizar(f"{sec.get('fuente', '')} {sec.get('titulo', '')}")
        bonus = len(tokens_q & titulo_tokens) * 0.5
        if len(solapamiento) >= 2 or (len(solapamiento) == 1 and bonus > 0):
            candidatos.append((len(solapamiento) + bonus, sec))
    candidatos.sort(key=lambda item: (-item[0], item[1]["fuente"]))
    return [
        {"fuente": sec["fuente"], "texto": sec["texto"]}
        for _, sec in candidatos[:k]
    ]


def construir_prompt(pregunta: str, fragmentos: list[dict[str, str]]) -> str:
    """Construye un prompt acotado al contexto recuperado sin instrucciones externas."""
    verificar_fragmentos(fragmentos)
    contexto = (
        "\n".join(f"- ({f['fuente']}) {f['texto']}" for f in fragmentos)
        if fragmentos
        else "(sin contexto relevante en el corpus)"
    )
    return (
        "Eres ModelLab AI. Responde en español usando únicamente el contexto siguiente. "
        "Si el contexto no cubre la pregunta, responde que no encuentras respaldo en el corpus.\n\n"
        f"Contexto:\n{contexto}\n\n"
        f"Pregunta: {pregunta.strip()}\n"
        "Respuesta:"
    )


def generar(
    prompt: str,
    fragmentos: list[dict[str, str]] | None = None,
    modelo_fn=None,
) -> str:
    """Genera texto a partir del prompt y los fragmentos usando el motor activo."""
    verificar_prompt(prompt)
    texto, _ = generar_desde_contexto(prompt, fragmentos=fragmentos, modelo_fn=modelo_fn)
    return verificar_texto_generado(texto)


def empaquetar(texto: str, fragmentos: list[dict[str, str]]) -> tuple[str, list[str]]:
    """Empaqueta respuesta y fuentes únicas, vaciando fuentes en abstenciones."""
    verificar_texto_generado(texto)
    verificar_fragmentos(fragmentos)
    limpio = texto.strip()
    if limpio.lower().startswith("no encuentro respaldo"):
        return verificar_empaquetado((limpio, []))
    fuentes: list[str] = []
    for fragmento in fragmentos:
        if fragmento["fuente"] not in fuentes:
            fuentes.append(fragmento["fuente"])
    return verificar_empaquetado((limpio, fuentes))


def ejecutar_cadena(
    pregunta: str,
    k: int = 2,
    corpus: list[dict[str, Any]] | None = None,
    modelo_fn=None,
) -> dict[str, Any]:
    """Ejecuta la cadena completa verificando cada contrato intermedio."""
    fragmentos = verificar_fragmentos(recuperar(pregunta, k=k, corpus=corpus))
    prompt = verificar_prompt(construir_prompt(pregunta, fragmentos))
    texto, modelo_usado = generar_desde_contexto(
        prompt, fragmentos=fragmentos, modelo_fn=modelo_fn
    )
    respuesta, fuentes = empaquetar(texto, fragmentos)
    return {
        "respuesta": respuesta,
        "fuentes": fuentes,
        "modelo_usado": modelo_usado,
        "fragmentos_usados": len(fragmentos),
    }
