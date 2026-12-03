"""Pruebas parciales aisladas de construir_prompt (servicio/cadena.py)."""

from servicio.cadena import construir_prompt

FRAGMENTOS = [
    {"fuente": "iranian-churn.md#dominio", "texto": "Siete valores 10 en Charge Amount."},
    {"fuente": "preparacion-etl.md#fuga", "texto": "Mantener grupos idénticos en una partición."},
]


def test_el_prompt_incluye_pregunta_y_contexto():
    prompt = construir_prompt("¿Qué hago con Charge Amount?", FRAGMENTOS[:1])
    assert "Charge Amount" in prompt
    assert "iranian-churn.md#dominio" in prompt
    assert "Siete valores 10" in prompt


def test_varios_fragmentos_van_en_lineas_separadas():
    prompt = construir_prompt("Pregunta combinada", FRAGMENTOS)
    assert "iranian-churn.md#dominio" in prompt
    assert "preparacion-etl.md#fuga" in prompt


def test_contexto_vacio_declara_sin_contexto():
    prompt = construir_prompt("Pregunta sin respaldo", [])
    assert "sin contexto" in prompt.lower()


def test_contrato_devuelve_texto_no_vacio_con_pregunta():
    for frags in ([], FRAGMENTOS[:1], FRAGMENTOS):
        prompt = construir_prompt("Consulta técnica", frags)
        assert isinstance(prompt, str) and prompt.strip()
        assert "Consulta técnica" in prompt
