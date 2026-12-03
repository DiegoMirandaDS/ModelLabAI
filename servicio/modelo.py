"""Selección del generador (simulado, respaldo o real Gemini) sin efectos al importar."""

from __future__ import annotations

import os

from servicio import config
from servicio.errores import ServicioNoDisponibleError
from servicio.respaldo import ModeloRespaldo, SIN_INFORMACION, respaldo_habilitado


class ModeloSimulado:
    """Generador determinista local basado exclusivamente en los fragmentos recuperados."""

    nombre = "simulado"

    def generar(self, prompt: str, fragmentos: list[dict[str, str]] | None = None) -> str:
        if not fragmentos:
            return SIN_INFORMACION
        partes = [f"[{idx}] {f['texto']}" for idx, f in enumerate(fragmentos, start=1)]
        return " ".join(partes)


def generar_desde_contexto(
    prompt: str,
    fragmentos: list[dict[str, str]] | None = None,
    modelo_fn=None,
) -> tuple[str, str]:
    """Ejecuta el generador configurado y devuelve (texto, nombre_modelo_usado)."""
    if modelo_fn is not None:
        return modelo_fn(prompt, fragmentos), "inyectado"

    modo = config.modo_modelo()
    if modo == "simulado":
        sim = ModeloSimulado()
        return sim.generar(prompt, fragmentos), sim.nombre

    # modo == "real"
    if not config.modelo_configurado():
        if respaldo_habilitado():
            resp = ModeloRespaldo()
            return resp.generar(prompt, fragmentos), resp.nombre
        raise ServicioNoDisponibleError(
            "El modo MODELO=real requiere configurar GEMINI_API_KEY en el entorno."
        )

    modelo_nombre = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite").strip() or "gemini-3.5-flash-lite"
    from src.orquestacion import crear_modelo

    llm = crear_modelo()
    salida = llm.invoke(prompt)
    texto = getattr(salida, "content", str(salida))
    return str(texto).strip() or SIN_INFORMACION, modelo_nombre
