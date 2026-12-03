"""Pruebas parciales de integracion en memoria de servicio/cadena.py."""

from servicio.cadena import ejecutar_cadena

CORPUS = [
    {
        "fuente": "iranian-churn.md#dominio",
        "titulo": "Dominio",
        "texto": "Charge Amount tiene siete valores 10 que se conservan para revisión.",
    }
]


def test_cadena_responde_con_fuente_en_modo_simulado(monkeypatch):
    monkeypatch.setenv("MODELO", "simulado")
    salida = ejecutar_cadena("¿Por qué se conserva el valor 10 de Charge Amount?", corpus=CORPUS)
    assert salida["fuentes"] == ["iranian-churn.md#dominio"]
    assert "Charge Amount" in salida["respuesta"]
    assert salida["modelo_usado"] == "simulado"


def test_cadena_se_abstiene_sin_respaldo(monkeypatch):
    monkeypatch.setenv("MODELO", "simulado")
    salida = ejecutar_cadena("¿Venden tarjetas de regalo?", corpus=CORPUS)
    assert salida["fuentes"] == []
    assert salida["respuesta"].lower().startswith("no encuentro respaldo")


def test_cadena_acepta_doble_inyectado():
    salida = ejecutar_cadena(
        "Charge Amount valor 10",
        corpus=CORPUS,
        modelo_fn=lambda _p, _f: "Respuesta sintética controlada.",
    )
    assert salida["respuesta"] == "Respuesta sintética controlada."
    assert salida["modelo_usado"] == "inyectado"


def test_contrato_salida_cadena_tiene_campos_esperados(monkeypatch):
    monkeypatch.setenv("MODELO", "simulado")
    salida = ejecutar_cadena("Charge Amount valor 10", corpus=CORPUS)
    assert set(salida.keys()) == {"respuesta", "fuentes", "modelo_usado", "fragmentos_usados"}
    assert isinstance(salida["fuentes"], list)
