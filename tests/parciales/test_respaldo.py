"""Pruebas parciales del componente de respaldo (servicio/respaldo.py)."""

from servicio.cadena import ejecutar_cadena
from servicio.respaldo import ModeloRespaldo, SIN_INFORMACION, respaldo_habilitado

CORPUS = [
    {
        "fuente": "preparacion-etl.md#fuga",
        "titulo": "Fuga de información",
        "texto": "Particionar antes de ajustar imputación o escalado.",
    }
]


def test_respaldo_deshabilitado_por_omision(monkeypatch):
    monkeypatch.delenv("PERMITIR_RESPALDO", raising=False)
    assert respaldo_habilitado() is False


def test_respaldo_se_activa_con_variable(monkeypatch):
    monkeypatch.setenv("PERMITIR_RESPALDO", "1")
    assert respaldo_habilitado() is True


def test_cadena_usa_respaldo_en_modo_real_sin_clave_si_esta_permitido(monkeypatch):
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setenv("PERMITIR_RESPALDO", "1")
    salida = ejecutar_cadena("¿Cómo evitar fuga al particionar?", corpus=CORPUS)
    assert salida["modelo_usado"] == "respaldo"
    assert salida["respuesta"].startswith("[Respaldo local]")
    assert salida["fuentes"] == ["preparacion-etl.md#fuga"]


def test_contrato_modelo_respaldo_devuelve_texto_valido():
    modelo = ModeloRespaldo()
    assert modelo.generar("prompt", []) == SIN_INFORMACION
    salida = modelo.generar("prompt", [{"fuente": "a.md#b", "texto": "Dato."}])
    assert isinstance(salida, str) and salida.startswith("[Respaldo local]")
