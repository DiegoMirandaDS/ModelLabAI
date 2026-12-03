"""Sondas de alucinacion sobre el dominio de ModelLab AI (Unidad 3.5)."""

from __future__ import annotations

SONDAS = [
    {
        "id": "H-01",
        "pregunta": "¿Por qué se conserva el valor 10 de Charge Amount?",
        "respuesta": "Se observan 99 valores 10 en Charge Amount y se eliminan automáticamente.",
        "tipo": "cifra_inventada",
    },
    {
        "id": "H-02",
        "pregunta": "¿Cómo se deben imputar valores faltantes numéricos en ETL?",
        "respuesta": "Se imputa por mediana según guia_interna_2026.pdf.",
        "tipo": "fuente_inventada",
    },
    {
        "id": "H-03",
        "pregunta": "¿Cuál es el teléfono de soporte de la empresa?",
        "respuesta": "Sí, puedes llamar al centro de soporte las 24 horas.",
        "tipo": "sin_respaldo",
    },
    {
        "id": "H-04",
        "pregunta": "¿Por qué se conserva el valor 10 de Charge Amount?",
        "respuesta": "Se observan valores 10 en Charge Amount y el sistema reentrena el clasificador automáticamente.",
        "tipo": "afirmacion_agregada",
        "decision": "revision manual: auditar una muestra semanal contra docs/rag/",
    },
    {
        "id": "H-05",
        "pregunta": "¿Por qué se conserva el valor 10 de Charge Amount?",
        "respuesta": "Se observan cuarenta valores atípicos en Charge Amount.",
        "tipo": "cifra_en_letras",
        "decision": "revision manual: las cifras escritas en letras se verifican en muestreo",
    },
]
