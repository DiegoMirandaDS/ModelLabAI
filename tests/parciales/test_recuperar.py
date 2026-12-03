"""Pruebas parciales aisladas del componente recuperar (servicio/cadena.py)."""

from servicio.cadena import recuperar

CORPUS_DOBLE = [
    {
        "fuente": "iranian-churn.md#dominio",
        "titulo": "Dominio y tiempo de observación",
        "texto": "Se observan siete valores 10 en Charge Amount frente al rango 0-9.",
    },
    {
        "fuente": "preparacion-etl.md#transformaciones",
        "titulo": "Perfilado y transformaciones",
        "texto": "Para faltantes numéricos, evaluar imputación por mediana en entrenamiento.",
    },
]


def test_recupera_fragmento_de_charge_amount():
    salida = recuperar("¿Por qué se conserva el valor 10 de Charge Amount?", corpus=CORPUS_DOBLE)
    assert len(salida) == 1
    assert salida[0]["fuente"] == "iranian-churn.md#dominio"


def test_recupera_por_sinonimo_de_nulos():
    salida = recuperar("¿Cómo tratar valores nulos en variables numéricas?", corpus=CORPUS_DOBLE)
    assert len(salida) == 1
    assert salida[0]["fuente"] == "preparacion-etl.md#transformaciones"


def test_pregunta_fuera_de_corpus_devuelve_lista_vacia():
    salida = recuperar("¿Cuál es el teléfono de soporte?", corpus=CORPUS_DOBLE)
    assert salida == []


def test_contrato_cada_fragmento_tiene_fuente_y_texto():
    for pregunta in (
        "Charge Amount valor 10",
        "imputación de faltantes numéricos",
        "tema inexistente",
    ):
        salida = recuperar(pregunta, corpus=CORPUS_DOBLE)
        assert isinstance(salida, list)
        for item in salida:
            assert set(item.keys()) == {"fuente", "texto"}
            assert isinstance(item["fuente"], str) and item["fuente"]
            assert isinstance(item["texto"], str) and item["texto"]
