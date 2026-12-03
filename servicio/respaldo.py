"""Componente de respaldo controlado ante ausencia de clave o cuota en modo real."""

from __future__ import annotations

import os

SIN_INFORMACION = (
    "No encuentro respaldo en el corpus técnico de ModelLab AI para responder esa pregunta."
)


def respaldo_habilitado() -> bool:
    return os.environ.get("PERMITIR_RESPALDO", "").strip().lower() in ("1", "true", "si", "sí")


class ModeloRespaldo:
    """Generador extractivo local usado solo cuando se habilita explícitamente PERMITIR_RESPALDO=1."""

    nombre = "respaldo"

    def generar(self, prompt: str, fragmentos: list[dict[str, str]] | None = None) -> str:
        if not fragmentos:
            return SIN_INFORMACION
        partes = [f"[{idx}] {f['texto']}" for idx, f in enumerate(fragmentos, start=1)]
        return "[Respaldo local] " + " ".join(partes)
