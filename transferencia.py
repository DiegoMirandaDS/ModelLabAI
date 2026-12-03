"""Registro estructurado de la prueba de transferencia de ModelLab AI (Unidad 3.6)."""

from __future__ import annotations

OBSERVACIONES = [
    {
        "id": "T-01",
        "etapa": "instalacion",
        "observacion": "El README indicaba dependencias pero no tenía sección dedicada de Instalación.",
        "causa": "documentacion",
        "accion": "Se agregó la sección Instalación con venv y requirements-dev.txt.",
        "estado": "resuelta",
    },
    {
        "id": "T-02",
        "etapa": "configuracion",
        "observacion": "Faltaban PERMITIR_RESPALDO y API_TRAZAS_PATH en .env.example.",
        "causa": "documentacion",
        "accion": "Se declararon las 7 variables en .env.example y en Configuración del README.",
        "estado": "resuelta",
    },
    {
        "id": "T-03",
        "etapa": "api",
        "observacion": "Faltaban ejemplos ejecutables con respuestas reales para /datasets/perfilar y /recomendar.",
        "causa": "documentacion",
        "accion": "Se generó docs/api.md con generar_api_md.py y ejemplos_api.py.",
        "estado": "resuelta",
    },
    {
        "id": "T-04",
        "etapa": "pruebas",
        "observacion": "La prueba en frío confirmó arranque HTTP y consulta con fuente sin .env local.",
        "causa": "verificacion",
        "accion": "Se incorporó probar_en_frio.py como comprobación reproducible.",
        "estado": "resuelta",
    },
    {
        "id": "T-05",
        "etapa": "recuperacion",
        "observacion": "Preguntas en inglés o con vocabulario sin sinónimo declarado no recuperan secciones en modo simulado.",
        "causa": "producto",
        "accion": "Declarada como limitación LIM-01 y trazada al riesgo R-09.",
        "estado": "limitacion",
    },
]
