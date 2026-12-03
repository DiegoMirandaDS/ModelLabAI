"""Guardias de contrato entre componentes de la cadena de ModelLab AI."""

from __future__ import annotations

from typing import Any


class ErrorContrato(ValueError):
    """Error lanzado cuando la salida de un componente rompe su contrato."""


def verificar_fragmentos(fragmentos: Any) -> list[dict[str, str]]:
    if not isinstance(fragmentos, list):
        raise ErrorContrato("recuperar debe devolver una lista de fragmentos.")
    for item in fragmentos:
        if not isinstance(item, dict):
            raise ErrorContrato("Cada fragmento debe ser un diccionario.")
        if "fuente" not in item or "texto" not in item:
            raise ErrorContrato("Cada fragmento debe incluir las claves 'fuente' y 'texto'.")
        if not isinstance(item["fuente"], str) or not isinstance(item["texto"], str):
            raise ErrorContrato("Las claves 'fuente' y 'texto' deben ser cadenas de texto.")
        if not item["fuente"].strip() or not item["texto"].strip():
            raise ErrorContrato("Las claves 'fuente' y 'texto' no pueden estar vacias.")
    return fragmentos


def verificar_prompt(prompt: Any) -> str:
    if not isinstance(prompt, str) or not prompt.strip():
        raise ErrorContrato("construir_prompt debe devolver un texto no vacio.")
    return prompt


def verificar_texto_generado(texto: Any) -> str:
    if not isinstance(texto, str) or not texto.strip():
        raise ErrorContrato("generar debe devolver una cadena de texto no vacia.")
    return texto


def verificar_empaquetado(resultado: Any) -> tuple[str, list[str]]:
    if not isinstance(resultado, tuple) or len(resultado) != 2:
        raise ErrorContrato("empaquetar debe devolver una tupla (respuesta, fuentes).")
    respuesta, fuentes = resultado
    if not isinstance(respuesta, str) or not respuesta.strip():
        raise ErrorContrato("La respuesta empaquetada debe ser texto no vacio.")
    if not isinstance(fuentes, list) or not all(isinstance(f, str) for f in fuentes):
        raise ErrorContrato("Las fuentes empaquetadas deben ser una lista de cadenas.")
    return respuesta, fuentes
