"""Pruebas parciales aisladas de empaquetar (servicio/cadena.py)."""

from servicio.cadena import empaquetar
from servicio.respaldo import SIN_INFORMACION


def test_empaquetar_deduplica_fuentes_preservando_orden():
    fragmentos = [
        {"fuente": "iranian-churn.md#dominio", "texto": "Fragmento 1."},
        {"fuente": "iranian-churn.md#dominio", "texto": "Fragmento 2."},
        {"fuente": "preparacion-etl.md#fuga", "texto": "Fragmento 3."},
    ]
    respuesta, fuentes = empaquetar("Respuesta fundamentada.", fragmentos)
    assert respuesta == "Respuesta fundamentada."
    assert fuentes == ["iranian-churn.md#dominio", "preparacion-etl.md#fuga"]


def test_abstencion_siempre_devuelve_fuentes_vacias():
    fragmentos = [{"fuente": "iranian-churn.md#dominio", "texto": "Texto irrelevante."}]
    respuesta, fuentes = empaquetar(SIN_INFORMACION, fragmentos)
    assert respuesta == SIN_INFORMACION
    assert fuentes == []


def test_empaquetar_recorta_espacios_externos():
    respuesta, fuentes = empaquetar("  Texto con espacios  ", [])
    assert respuesta == "Texto con espacios"
    assert fuentes == []


def test_contrato_empaquetar_devuelve_tupla_texto_y_lista():
    for texto, frags in (
        ("Texto válido", [{"fuente": "doc.md#sec", "texto": "Evidencia."}]),
        (SIN_INFORMACION, []),
    ):
        resultado = empaquetar(texto, frags)
        assert isinstance(resultado, tuple) and len(resultado) == 2
        assert isinstance(resultado[0], str) and resultado[0]
        assert isinstance(resultado[1], list)
        assert all(isinstance(f, str) for f in resultado[1])
