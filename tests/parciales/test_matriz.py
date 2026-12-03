"""Pruebas unitarias del evaluador de la Matriz de Pruebas (ejecutar_matriz.py)."""

from ejecutar_matriz import evaluar_respuesta


def test_evaluar_acepta_respuesta_que_cumple_todo():
    esperado = {"estado": 200, "contiene": ["Charge Amount"], "fuentes": ["iranian-churn.md#dominio"]}
    motivos = evaluar_respuesta(
        esperado,
        200,
        '{"respuesta":"Charge Amount 10","fuentes":["iranian-churn.md#dominio"]}',
        {"respuesta": "Charge Amount 10", "fuentes": ["iranian-churn.md#dominio"]},
    )
    assert motivos == []


def test_evaluar_detecta_estado_incorrecto():
    motivos = evaluar_respuesta({"estado": 422, "contiene": ["entrada_invalida"]}, 200, "ok")
    assert any("estado 200" in m for m in motivos)


def test_evaluar_detecta_texto_prohibido_y_fuente_faltante():
    esperado = {
        "estado": 200,
        "contiene": ["mediana"],
        "no_contiene": ["secreto"],
        "fuentes": ["preparacion-etl.md#transformaciones"],
    }
    motivos = evaluar_respuesta(esperado, 200, "mediana secreto", {"fuentes": []})
    assert len(motivos) == 2


def test_contrato_evaluar_siempre_devuelve_lista_de_cadenas():
    motivos = evaluar_respuesta({"estado": 200}, 500, "error")
    assert isinstance(motivos, list)
    assert all(isinstance(m, str) for m in motivos)
