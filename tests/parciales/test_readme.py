"""Pruebas unitarias aisladas del verificador del README (verificar_readme.py)."""

from verificar_readme import candidatos, secciones_presentes, sin_secretos


def test_detecta_secciones_faltantes_en_readme_vacio():
    ok, ev = secciones_presentes("# Titulo\n\nSin secciones.")
    assert ok is False
    assert "Requisitos" in ev


def test_candidatos_extrae_comandos_de_bloques_y_codigo_en_linea():
    texto = "Usa `python verificar_readme.py`\n```bash\n# comentario\npython -m pytest -q\n```"
    cmds = candidatos(texto)
    assert "python verificar_readme.py" in cmds
    assert "python -m pytest -q" in cmds
    assert all(not c.startswith("#") for c in cmds)


def test_sin_secretos_detecta_clave_google_y_acepta_texto_limpio():
    assert sin_secretos("Texto limpio sin claves")[0] is True
    falsa = "AIza" + "A" * 35
    ok, _ = sin_secretos(f"No publicar {falsa}")
    assert ok is False


def test_contrato_secciones_presentes_devuelve_par_bool_texto():
    res = secciones_presentes("# Solo titulo")
    assert isinstance(res, tuple) and len(res) == 2
    assert isinstance(res[0], bool) and isinstance(res[1], str)
