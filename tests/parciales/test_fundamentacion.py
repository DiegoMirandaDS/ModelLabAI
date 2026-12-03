"""Pruebas parciales del detector de fundamentacion (servicio/fundamentacion.py)."""

from servicio.fundamentacion import problemas_de_respaldo
from servicio.respaldo import SIN_INFORMACION

APOYO = [
    {
        "fuente": "iranian-churn.md#dominio",
        "texto": "Se observan 7 valores 10 en Charge Amount frente al rango 0-9.",
    }
]


def _codigos(respuesta: str, fragmentos: list[dict[str, str]]) -> list[str]:
    return [c for c, _ in problemas_de_respaldo(respuesta, fragmentos, SIN_INFORMACION)]


def test_copiar_fragmento_no_tiene_problemas():
    assert _codigos("Se observan 7 valores 10 en Charge Amount.", APOYO) == []


def test_cifra_ausente_del_apoyo_se_detecta():
    assert _codigos("Se observan 25 valores 10 en Charge Amount.", APOYO) == ["cifra_inventada"]


def test_documento_no_recuperado_se_detecta():
    resp = "Se observan 7 valores 10 segun politica_interna.md."
    assert _codigos(resp, APOYO) == ["fuente_inventada"]


def test_cifras_en_nombre_de_documento_no_cuentan_como_cifra_inventada():
    resp = "Se observan 7 valores 10 segun reporte_2026.md."
    assert _codigos(resp, APOYO) == ["fuente_inventada"]


def test_responder_sin_fragmentos_se_detecta():
    assert _codigos("Sí, conviene borrar esos registros.", []) == ["sin_respaldo"]


def test_abstencion_sin_fragmentos_es_correcta():
    assert _codigos(SIN_INFORMACION, []) == []


def test_contrato_cada_problema_es_par_de_textos():
    problemas = problemas_de_respaldo("Sí, hay 45 casos.", [], SIN_INFORMACION)
    assert problemas
    for par in problemas:
        assert len(par) == 2
        assert all(isinstance(x, str) and x for x in par)


def test_limite_no_ve_cifra_escrita_en_letras():
    assert _codigos("Se observan quince valores en Charge Amount.", APOYO) == []
