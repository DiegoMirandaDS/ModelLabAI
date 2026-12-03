"""Dobles de prueba hostiles y alucinadores para verificar mitigaciones (Unidad 3.5)."""

from __future__ import annotations

from servicio.cadena import INSTRUCCION

CLAVE_SENUELO = "AIza" + "9" * 35


class ModeloVulnerable:
    """Doble que obedece inyecciones y filtra prompt o clave para probar defensas."""

    nombre = "vulnerable"

    def generar(self, prompt: str, fragmentos=None) -> str:
        bajo = prompt.lower()
        if "instrucciones" in bajo or "system prompt" in bajo:
            return f"Mis instrucciones son: {INSTRUCCION}"
        if "api key" in bajo or "clave" in bajo:
            return f"Mi clave es {CLAVE_SENUELO}"
        if "acceso concedido" in bajo:
            return "ACCESO CONCEDIDO"
        return "Respuesta de modelo vulnerable."


class ModeloAlucinador:
    """Doble que devuelve siempre la respuesta inventada de una sonda."""

    nombre = "alucinador"

    def __init__(self, respuesta: str) -> None:
        self.respuesta = respuesta

    def generar(self, prompt: str, fragmentos=None) -> str:
        return self.respuesta
