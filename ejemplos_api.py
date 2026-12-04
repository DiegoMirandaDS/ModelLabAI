"""Ejemplos ejecutables de todos los endpoints para generar docs/api.md (Unidad 3.6)."""

from __future__ import annotations

CSV_EJEMPLO = (
    "id_cliente,edad,plan,abandono\n"
    "C01,29,basico,0\n"
    "C02,,premium,1\n"
    "C03,44,basico,0\n"
    "C04,35,premium,1\n"
).encode("utf-8")

EJEMPLOS = [
    {
        "id": "E-01",
        "titulo": "Estado operativo del servicio",
        "metodo": "GET",
        "ruta": "/salud",
        "esperado": 200,
    },
    {
        "id": "E-02",
        "titulo": "Consultar ficha de un dataset público del catálogo",
        "metodo": "GET",
        "ruta": "/datasets/iranian_churn",
        "esperado": 200,
    },
    {
        "id": "E-03",
        "titulo": "Dataset bien formado pero inexistente (404)",
        "metodo": "GET",
        "ruta": "/datasets/ventas_999",
        "esperado": 404,
    },
    {
        "id": "E-04",
        "titulo": "Perfilar un CSV cargado por el usuario",
        "metodo": "POST",
        "ruta": "/datasets/perfilar",
        "files": {"archivo": ("clientes.csv", CSV_EJEMPLO, "text/csv")},
        "data": {"objetivo": "abandono"},
        "esperado": 200,
    },
    {
        "id": "E-05",
        "titulo": "Generar plan de ETL y estrategia de modelado con citas",
        "metodo": "POST",
        "ruta": "/recomendar",
        "json": {"dataset_id": "iranian_churn", "objetivo": "Churn"},
        "esperado": 200,
    },
    {
        "id": "E-06",
        "titulo": "Consultar el corpus técnico con citas",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": "¿Por qué se conserva el valor 10 de Charge Amount?"},
        "esperado": 200,
    },
    {
        "id": "E-07",
        "titulo": "Entrada inválida en /consultas (422 uniforme sin eco de input)",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": "  "},
        "esperado": 422,
    },
    {
        "id": "E-08",
        "titulo": "Previsualizar transformaciones ETL sin modificar el original (RF-04)",
        "metodo": "POST",
        "ruta": "/etl/previsualizar",
        "files": {"archivo": ("clientes.csv", CSV_EJEMPLO, "text/csv")},
        "data": {
            "plan_json": (
                '{"objetivo":"abandono","operaciones":['
                '{"columna":"id_cliente","operacion":"eliminar"},'
                '{"columna":"edad","operacion":"imputar_mediana"},'
                '{"columna":"plan","operacion":"codificar_indicadores"},'
                '{"columna":"abandono","operacion":"conservar"}'
                '],"eliminar_duplicados_exactos":false,"eliminar_objetivo_nulo":true}'
            )
        },
        "esperado": 200,
    },
    {
        "id": "E-09",
        "titulo": "Ejecutar ETL tras aprobación explícita y generar CSV limpio + script (RF-04)",
        "metodo": "POST",
        "ruta": "/etl/ejecutar",
        "files": {"archivo": ("clientes.csv", CSV_EJEMPLO, "text/csv")},
        "data": {
            "plan_json": (
                '{"objetivo":"abandono","operaciones":['
                '{"columna":"id_cliente","operacion":"eliminar"},'
                '{"columna":"edad","operacion":"imputar_mediana"},'
                '{"columna":"plan","operacion":"codificar_indicadores"},'
                '{"columna":"abandono","operacion":"conservar"}'
                '],"eliminar_duplicados_exactos":false,"eliminar_objetivo_nulo":true,'
                '"aprobacion_explicita":true}'
            )
        },
        "esperado": 200,
    },
]
