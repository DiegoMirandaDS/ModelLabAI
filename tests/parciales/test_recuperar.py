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


def test_ponderacion_idf_prioriza_termino_tecnico_especifico():
    corpus = [
        {
            "fuente": "a.md#generico",
            "titulo": "Resumen de datos",
            "texto": "Los datos tabulares requieren revision general de datos y variables.",
        },
        {
            "fuente": "b.md#especifico",
            "titulo": "Calibración",
            "texto": "Los datos se verifican con Brier score y calibración sigmoide.",
        },
        {
            "fuente": "c.md#otro",
            "titulo": "Notas",
            "texto": "Los datos tabulares también aparecen aquí con variables.",
        },
    ]
    salida = recuperar("¿Cómo usar Brier score en datos?", k=1, corpus=corpus)
    assert len(salida) == 1
    assert salida[0]["fuente"] == "b.md#especifico"


def test_recupera_nuevas_guias_tecnicas_del_corpus_real():
    casos = [
        ("¿Cuándo usar SHAP e importancia por permutación?", "modelos-tabulares.md#interpretabilidad"),
        ("¿Cómo validar series temporales con TimeSeriesSplit y calibración?", "validacion-y-ajuste.md"),
        ("¿Cuándo usar RobustScaler frente a StandardScaler con outliers?", "ingenieria-caracteristicas.md#escalado-codificacion"),
        ("¿Diferencia entre MAE, RMSE y R2 en regresión tabular?", "regresion-y-multiclase.md#regresion"),
        ("¿Qué diferencia hay entre macro y weighted F1 en multiclase?", "regresion-y-multiclase.md#multiclase"),
    ]
    for pregunta, prefijo_esperado in casos:
        salida = recuperar(pregunta, k=2)
        assert salida, f"Sin resultados para: {pregunta}"
        assert any(item["fuente"].startswith(prefijo_esperado) for item in salida), (
            f"Para '{pregunta}' se esperaba '{prefijo_esperado}' y devolvió {[i['fuente'] for i in salida]}"
        )
    assert recuperar("¿Cuál es el teléfono de soporte de la empresa?") == []
