"""Lectura diferida de variables de entorno del servicio (sin secretos en codigo)."""

from __future__ import annotations

import os


class ConfiguracionIncompleta(RuntimeError):
    """Falta una variable obligatoria en tiempo de ejecucion."""


def entorno() -> str:
    return os.environ.get("ENTORNO", "desarrollo").strip() or "desarrollo"


def modo_modelo() -> str:
    valor = os.environ.get("MODELO", "simulado").strip().lower()
    return "real" if valor == "real" else "simulado"


def modelo_configurado() -> bool:
    return bool(os.environ.get("GEMINI_API_KEY", "").strip())


def clave_modelo() -> str:
    clave = os.environ.get("GEMINI_API_KEY", "").strip()
    if not clave:
        raise ConfiguracionIncompleta("Falta la variable de entorno GEMINI_API_KEY.")
    return clave
