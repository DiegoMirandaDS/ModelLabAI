"""Pruebas parciales aisladas del medidor del guion de defensa (Unidad 3.7)."""

from __future__ import annotations

import re

import medir_guion as m

TEXTO = m.GUION.read_text(encoding="utf-8")
DICE = int(re.search(r"(\d+)\s+pruebas", TEXTO).group(1))


def test_el_guion_del_proyecto_cumple_reglas_sin_subprocesos():
    for regla in (
        m.secciones_y_tiempo,
        m.palabras_por_seccion,
        m.identificadores,
        m.riesgos_mayores,
        m.tecnologias,
        m.diapositivas,
        m.demo_coincide,
        m.pendientes_y_secretos,
    ):
        ok, evidencia = regla(TEXTO)
        assert ok, evidencia


def test_una_seccion_que_no_cabe_en_su_tiempo_falla():
    largo = TEXTO.replace(
        "## 2. Arquitectura",
        "Otra frase de relleno tecnico. " * 14 + "\n\n## 2. Arquitectura",
    )
    ok, evidencia = m.palabras_por_seccion(largo)
    assert not ok
    assert "problema" in evidencia


def test_un_tiempo_que_no_suma_ocho_falla():
    ok, evidencia = m.secciones_y_tiempo(
        TEXTO.replace("## 2. Arquitectura (2 min)", "## 2. Arquitectura (3 min)")
    )
    assert not ok
    assert "9" in evidencia


def test_identificador_inexistente_falla():
    ok, evidencia = m.identificadores(TEXTO.replace("D-06", "D-99", 1))
    assert not ok
    assert "D-99" in evidencia


def test_riesgo_mayor_ausente_falla():
    sin_r01 = TEXTO.replace("R-01", "R-02")
    ok, evidencia = m.riesgos_mayores(sin_r01)
    assert not ok
    assert "R-01" in evidencia


def test_tecnologia_ausente_en_codigo_falla():
    con_redis = TEXTO + "\nUsamos Redis en cache.\n"
    ok, evidencia = m.tecnologias(con_redis)
    assert not ok
    assert "Redis" in evidencia


def test_una_cifra_vieja_falla(monkeypatch):
    monkeypatch.setattr(m, "pruebas_que_pasan", lambda: DICE + 1)
    ok, evidencia = m.cifras(TEXTO)
    assert not ok
    assert f"dice {DICE} pruebas y hay {DICE + 1}" in evidencia


def test_las_cifras_vigentes_pasan(monkeypatch):
    monkeypatch.setattr(m, "pruebas_que_pasan", lambda: DICE)
    ok, evidencia = m.cifras(TEXTO)
    assert ok, evidencia


def test_un_guion_sin_cifras_no_pasa_en_vacio():
    ok, _ = m.cifras("Un guion sin numeros.")
    assert not ok


def test_demo_con_paso_faltante_o_distinto_falla():
    sin_paso = TEXTO.replace("- PASO-7 Una falla honesta sin modelo\n", "")
    ok, _ = m.demo_coincide(sin_paso)
    assert not ok

    renombrado = TEXTO.replace("- PASO-1 Servicio vivo", "- PASO-1 Otro titulo")
    ok2, _ = m.demo_coincide(renombrado)
    assert not ok2


def test_demasiadas_diapositivas_falla():
    extras = "\n| 7 | Cierre | Extra 1 |\n| 8 | Cierre | Extra 2 |\n| 9 | Cierre | Extra 3 |\n"
    ok, evidencia = m.diapositivas(TEXTO + extras)
    assert not ok
    assert "maximo" in evidencia
