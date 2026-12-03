"""Pruebas parciales aisladas del componente de generacion (servicio/modelo.py y servicio/cadena.py)."""

import pytest

from servicio.cadena import generar
from servicio.errores import ServicioNoDisponibleError
from servicio.modelo import ModeloSimulado
from servicio.respaldo import SIN_INFORMACION

FRAGMENTOS = [{"fuente": "preparacion-etl.md#fuga", "texto": "Particionar antes de imputar."}]


def test_modelo_simulado_usa_texto_de_fragmentos():
    texto = ModeloSimulado().generar("prompt de prueba", FRAGMENTOS)
    assert "Particionar antes de imputar." in texto


def test_modelo_simulado_sin_fragmentos_se_abstiene():
    texto = ModeloSimulado().generar("prompt vacío", [])
    assert texto == SIN_INFORMACION


def test_modo_real_sin_clave_lanza_503(monkeypatch):
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("PERMITIR_RESPALDO", raising=False)
    with pytest.raises(ServicioNoDisponibleError):
        generar("prompt de prueba", fragmentos=FRAGMENTOS)


def test_contrato_generar_devuelve_texto_no_vacio(monkeypatch):
    monkeypatch.setenv("MODELO", "simulado")
    for frags in ([], FRAGMENTOS):
        salida = generar("prompt válido", fragmentos=frags)
        assert isinstance(salida, str) and salida.strip()
