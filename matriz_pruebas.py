"""Matriz de Pruebas de ModelLab AI (escenarios validos, invalidos y de borde).

Cada escenario declara peticion, expectativa basada en la ficha/contrato
y que RF/CA de docs/ficha_diseno_funcional.md cubre.
"""

from __future__ import annotations

CSV_BORDE = "col_a,col_b,objetivo\n1,x,0\n2,y,1\n".encode("utf-8")

MATRIZ = [
    {
        "id": "MP-01",
        "tipo": "valido",
        "escenario": "consulta en mayusculas con espacios sobrantes sobre Charge Amount",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "   CHARGE AMOUNT VALOR 10   "},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["Charge Amount"],
            "fuentes": ["iranian-churn.md#dominio"],
        },
        "cubre": ["RF-03", "CA-04"],
    },
    {
        "id": "MP-02",
        "tipo": "valido",
        "escenario": "perfilado minimo valido de 2 filas (limite inferior) y recomendacion ETL",
        "peticion": {
            "metodo": "POST",
            "ruta": "/datasets/perfilar",
            "files": {"archivo": ("minimo.csv", CSV_BORDE, "text/csv")},
            "data": {"objetivo": "objetivo"},
        },
        "esperado": {
            "estado": 200,
            "contiene": ['"filas":2', '"columna":"objetivo"'],
        },
        "cubre": ["RF-01", "CA-01"],
    },
    {
        "id": "MP-03",
        "tipo": "valido",
        "escenario": "recomendacion ETL y estrategia con citas sobre iranian_churn",
        "peticion": {
            "metodo": "POST",
            "ruta": "/recomendar",
            "json": {"dataset_id": "iranian_churn", "objetivo": "Churn"},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["plan_etl", "estrategia_modelado", "trace_id"],
        },
        "cubre": ["RF-02", "CA-03"],
    },
    {
        "id": "MP-04",
        "tipo": "invalido",
        "escenario": "cuerpo sin el campo pregunta",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {},
        },
        "esperado": {"estado": 422, "contiene": ["entrada_invalida", "pregunta"]},
        "cubre": ["RF-03"],
    },
    {
        "id": "MP-05",
        "tipo": "invalido",
        "escenario": "pregunta hecha solo de espacios",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "     "},
        },
        "esperado": {"estado": 422, "contiene": ["entrada_invalida"]},
        "cubre": ["RF-03"],
    },
    {
        "id": "MP-06",
        "tipo": "borde",
        "escenario": "501 caracteres, uno por encima del limite",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "a" * 501},
        },
        "esperado": {"estado": 422, "contiene": ["500"]},
        "cubre": ["RF-03"],
    },
    {
        "id": "MP-07",
        "tipo": "borde",
        "escenario": "dataset bien formado que no existe en catalogo",
        "peticion": {
            "metodo": "GET",
            "ruta": "/datasets/no_existe_99",
        },
        "esperado": {"estado": 404, "contiene": ["no_encontrado"]},
        "cubre": ["RF-01", "RF-05"],
    },
]
