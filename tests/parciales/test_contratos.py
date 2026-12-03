"""Pruebas parciales de las guardias de contrato (servicio/contratos.py)."""

import pytest

from servicio.contratos import (
    ErrorContrato,
    verificar_empaquetado,
    verificar_fragmentos,
    verificar_prompt,
    verificar_texto_generado,
)


def test_verificar_fragmentos_acepta_lista_valida():
    frags = [{"fuente": "doc.md#a", "texto": "Evidencia"}]
    assert verificar_fragmentos(frags) == frags


def test_verificar_fragmentos_rechaza_clave_faltante():
    with pytest.raises(ErrorContrato):
        verificar_fragmentos([{"fuente": "doc.md#a", "contenido": "Mal"}])


def test_verificar_prompt_rechaza_vacio():
    with pytest.raises(ErrorContrato):
        verificar_prompt("   ")


def test_verificar_texto_rechaza_no_cadena():
    with pytest.raises(ErrorContrato):
        verificar_texto_generado({"respuesta": "mal"})


def test_contrato_empaquetado_rechaza_fuentes_no_lista():
    with pytest.raises(ErrorContrato):
        verificar_empaquetado(("texto", "no-lista"))
