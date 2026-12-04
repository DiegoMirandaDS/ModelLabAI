"""Pruebas parciales aisladas de la rubrica y el verificador del Gate 3 (Unidad 3.7)."""

from __future__ import annotations

from pathlib import Path

import rubrica_gate3 as r
import verificar_gate3 as g


def perfectos() -> dict[str, tuple[int, int]]:
    return {nombre: (1, 1) for nombre in g.FUENTES}


def test_pesos_suman_cien_y_fuentes_estan_sincronizadas():
    assert sum(c["peso"] for c in r.CRITERIOS) == 100
    referenciadas = {f for c in r.CRITERIOS for f in c["fuentes"]}
    referenciadas |= {f for nc in r.NO_COMPENSABLES for f in nc["fuentes"]}
    assert referenciadas == set(g.FUENTES)


def test_cada_fuente_apunta_a_archivos_existentes():
    for nombre, (orden, _) in g.FUENTES.items():
        if "pytest" in orden:
            rutas = [a for a in orden if a.startswith("tests/")]
            for ruta in rutas:
                assert Path(ruta).is_file(), f"{nombre}: falta {ruta}"
        else:
            script = orden[1]
            assert Path(script).is_file(), f"{nombre}: falta {script}"


def test_una_fuente_a_medias_resta_solo_su_parte():
    resultados = perfectos()
    resultados["readme"] = (4, 8)
    por_id = {c["id"]: p for c, p, _ in g.puntuar(resultados)}
    assert por_id["C7"] == 5 * (0.5 + 1.0) / 2
    assert por_id["C1"] == 10


def test_un_criterio_sin_evidencia_vale_cero():
    resultados = {
        f: v for f, v in perfectos().items() if f not in ("readme", "transferencia")
    }
    por_id = {c["id"]: p for c, p, _ in g.puntuar(resultados)}
    assert por_id["C7"] == 0


def test_un_secreto_expuesto_no_se_compensa_con_el_resto():
    resultados = perfectos()
    resultados["secretos"] = (4, 5)
    fallan = g.no_compensables_que_fallan(resultados)
    assert [nc["id"] for nc, _ in fallan] == ["NC-4"]
    assert g.decidir(95.0, fallan, [])[0] == "NO APRUEBA"


def test_sin_evidencia_de_un_no_compensable_tambien_falla():
    resultados = perfectos()
    del resultados["secretos"]
    fallan = g.no_compensables_que_fallan(resultados)
    assert "sin evidencia" in fallan[0][1]
    assert "NC-3" not in [nc["id"] for nc, _ in fallan]
    assert [i for i, _ in g.confirma_el_evaluador()] == ["NC-3", "NC-4"]


def test_escala_de_nota_y_estado_provisional():
    assert g.nota(60) == 4.0
    assert g.nota(100) == 7.0
    assert g.decidir(100.0, [], ["stack"])[0] == "PROVISIONAL"
    assert g.decidir(100.0, [], [])[0] == "APRUEBA"
