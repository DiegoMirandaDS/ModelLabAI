"""Pruebas unitarias aisladas de verificar_decisiones.py y del limite LIM-01."""

from servicio.cadena import recuperar
from verificar_decisiones import decisiones_completas, leer_decisiones, leer_limitaciones


def test_leer_decisiones_carga_al_menos_cinco():
    decs = leer_decisiones()
    assert len(decs) >= 5
    ok, _ = decisiones_completas(decs)
    assert ok is True


def test_leer_limitaciones_carga_las_cuatro_filas():
    lims = leer_limitaciones()
    assert {"LIM-01", "LIM-02", "LIM-03", "LIM-04"}.issubset(lims)


def test_limite_lim01_consulta_en_ingles_sin_sinonimo_devuelve_vacio():
    salida = recuperar("How should I handle seasonal forecasting horizons in retail?")
    assert salida == []


def test_contrato_decisiones_completas_devuelve_par_bool_texto():
    res = decisiones_completas({})
    assert isinstance(res, tuple) and len(res) == 2
    assert res[0] is False
