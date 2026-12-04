"""Pruebas parciales aisladas del ensayo de la demostracion (Unidad 3.7)."""

from __future__ import annotations

import ensayo_demo as e


def test_evaluar_acepta_paso_correcto():
    paso = e.PASOS[0]
    ok, evidencia = e.evaluar(paso, 200, '{"estado":"ok","modelo":"simulado"}', 0.05)
    assert ok, evidencia


def test_evaluar_rechaza_estado_texto_o_latencia():
    paso = e.PASOS[0]
    ok_estado, _ = e.evaluar(paso, 500, '{"modelo":"simulado"}', 0.05)
    assert not ok_estado

    ok_texto, _ = e.evaluar(paso, 200, '{"estado":"ok"}', 0.05)
    assert not ok_texto

    ok_lento, _ = e.evaluar(paso, 200, '{"modelo":"simulado"}', e.TOPE_DE_RESPUESTA + 0.5)
    assert not ok_lento


def test_si_el_servicio_no_arranca_ningun_paso_pasa_en_vacio():
    resultados, _, _ = e.ensayar({"con_modelo": None, "sin_modelo": None})
    assert len(resultados) == len(e.PASOS)
    assert not any(ok for _, _, ok, _ in resultados)


def test_hablar_mas_de_la_cuenta_no_cabe():
    ok_no, _ = e.tiempo(habla=70.0, servicio=0.0)
    assert not ok_no
    ok_si, _ = e.tiempo(habla=45.0, servicio=0.0)
    assert ok_si


def test_normalizar_texto_estabiliza_trace_id():
    a = '{"respuesta":"ok","trace_id":"trace-1111aaaa"}'
    b = '{"respuesta":"ok","trace_id":"trace-9999ffff"}'
    assert e.normalizar_texto(a) == e.normalizar_texto(b)


def test_documento_respaldo_incluye_huella_y_pasos():
    registros = [[p["estado"], "{}"] for p in e.PASOS]
    doc = e.documento(registros)
    assert "Huella del respaldo:" in doc
    for p in e.PASOS:
        assert f"## {p['id']} {p['titulo']}" in doc
