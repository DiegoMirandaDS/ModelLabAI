"""Registro de observabilidad JSONL por consulta (fecha, pregunta, latencias, tokens y costo)."""

from __future__ import annotations

from datetime import datetime, timezone
import json
import os
from pathlib import Path
from typing import Any

from servicio import seguridad

RAIZ = Path(__file__).resolve().parents[1]
OBSERVABILIDAD_POR_DEFECTO = RAIZ / "logs" / "consultas.jsonl"

# Tarifas públicas de referencia (USD por 1M de tokens: entrada, salida).
TARIFAS_USD_POR_MILLON: dict[str, tuple[float, float]] = {
    "gemini-3.5-flash-lite": (0.30, 2.50),
    "gemini-2.5-flash-lite": (0.10, 0.40),
    "gemini-2.5-flash": (0.30, 2.50),
    "gemini-2.0-flash": (0.10, 0.40),
}


def estimar_tokens(texto: str) -> int:
    """Estima tokens de forma determinista (~4 caracteres por token) para modo local."""
    limpio = (texto or "").strip()
    if not limpio:
        return 0
    return max(1, round(len(limpio) / 4))


def estimar_costo_usd(modelo: str, tokens_entrada: int, tokens_salida: int) -> float:
    """Calcula el costo estimado en USD según el modelo usado."""
    clave = (modelo or "").strip().removeprefix("models/")
    tarifa = TARIFAS_USD_POR_MILLON.get(clave)
    if tarifa is None:
        return 0.0
    entrada = max(0, int(tokens_entrada))
    salida = max(0, int(tokens_salida))
    return round((entrada * tarifa[0] + salida * tarifa[1]) / 1_000_000, 8)


def sanitizar_pregunta(pregunta: str) -> str:
    """Elimina cualquier patrón con forma de API key antes de persistir el registro."""
    return seguridad.limpiar_salida(pregunta or "")


def ruta_observabilidad() -> Path:
    """Resuelve la ruta del archivo JSONL de observabilidad desde el entorno."""
    valor = os.environ.get("API_OBSERVABILIDAD_PATH", "").strip()
    if not valor:
        return OBSERVABILIDAD_POR_DEFECTO
    ruta = Path(valor)
    return ruta if ruta.is_absolute() else (RAIZ / ruta)


def registrar_observabilidad(
    *,
    operacion: str,
    trace_id: str,
    pregunta: str,
    modelo: str,
    estado: str,
    latencia_por_etapa_ms: dict[str, float],
    tokens_entrada: int,
    tokens_salida: int,
    fuente_tokens: str,
    fuentes: list[str] | None = None,
) -> dict[str, Any]:
    """Agrega una línea JSONL de observabilidad y devuelve el registro escrito."""
    evento: dict[str, Any] = {
        "fecha": datetime.now(timezone.utc).isoformat(),
        "trace_id": trace_id,
        "operacion": operacion,
        "estado": estado,
        "modelo": modelo,
        "pregunta": sanitizar_pregunta(pregunta),
        "latencia_por_etapa_ms": {
            k: round(float(v), 2) for k, v in latencia_por_etapa_ms.items()
        },
        "tokens_entrada": int(tokens_entrada),
        "tokens_salida": int(tokens_salida),
        "fuente_tokens": fuente_tokens,
        "costo_estimado_usd": estimar_costo_usd(modelo, tokens_entrada, tokens_salida),
        "fuentes": list(fuentes or []),
    }
    ruta = ruta_observabilidad()
    try:
        ruta.parent.mkdir(parents=True, exist_ok=True)
        with ruta.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(evento, ensure_ascii=False) + "\n")
    except OSError:
        pass
    return evento
