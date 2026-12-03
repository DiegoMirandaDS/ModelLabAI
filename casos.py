"""Tabla de casos validos e invalidos compartida por pytest, cliente externo y registro."""

from __future__ import annotations

LARGA = "a" * 600

CSV_VALIDO = (
    "id_cliente,edad,plan,monto,abandono\n"
    "C01,28,basico,120.5,0\n"
    "C02,,premium,340.0,1\n"
    "C03,45,basico,95.0,0\n"
    "C04,31,premium,210.0,1\n"
)

CASOS = [
    # Casos validos (V-)
    {
        "id": "V-01",
        "descripcion": "Comprobacion de salud del servicio",
        "metodo": "GET",
        "ruta": "/salud",
        "estado": 200,
        "contiene": '"estado":"ok"',
    },
    {
        "id": "V-02",
        "descripcion": "Ficha del dataset publico iranian_churn",
        "metodo": "GET",
        "ruta": "/datasets/iranian_churn",
        "estado": 200,
        "contiene": "Iranian Churn",
    },
    {
        "id": "V-03",
        "descripcion": "CA-01: perfilado del dataset de catalogo iranian_churn",
        "metodo": "POST",
        "ruta": "/datasets/perfilar",
        "data": {"dataset_id": "iranian_churn"},
        "estado": 200,
        "contiene": '"filas":3150',
    },
    {
        "id": "V-04",
        "descripcion": "CA-01: perfilado de un CSV generico cargado por el usuario",
        "metodo": "POST",
        "ruta": "/datasets/perfilar",
        "files": {"archivo": ("clientes_demo.csv", CSV_VALIDO.encode("utf-8"), "text/csv")},
        "data": {"objetivo": "abandono"},
        "estado": 200,
        "contiene": '"columna":"abandono"',
    },
    {
        "id": "V-05",
        "descripcion": "CA-03: recomendacion de ETL y modelado con citas",
        "metodo": "POST",
        "ruta": "/recomendar",
        "json": {"dataset_id": "iranian_churn", "objetivo": "Churn"},
        "estado": 200,
        "contiene": "plan_etl",
    },
    {
        "id": "V-06",
        "descripcion": "CA-04: consulta RAG cubierta por iranian-churn.md",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": "¿Por qué se conserva el valor 10 de Charge Amount?"},
        "estado": 200,
        "contiene": "iranian-churn.md",
    },
    {
        "id": "V-07",
        "descripcion": "CA-05: consulta fuera de corpus devuelve fuentes vacias",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": "¿Cuál es el teléfono de soporte de la empresa?"},
        "estado": 200,
        "contiene": '"fuentes":[]',
    },
    # Casos invalidos (I-)
    {
        "id": "I-01",
        "descripcion": "Falta el campo obligatorio pregunta en /consultas",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {},
        "estado": 422,
        "contiene": '"codigo":"entrada_invalida"',
    },
    {
        "id": "I-02",
        "descripcion": "Pregunta vacia en /consultas",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": ""},
        "estado": 422,
        "contiene": "at least 3 characters",
    },
    {
        "id": "I-03",
        "descripcion": "Pregunta solo con espacios en /consultas",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": "   "},
        "estado": 422,
        "contiene": "al menos 3 caracteres",
    },
    {
        "id": "I-04",
        "descripcion": "Pregunta excede limite de 500 caracteres",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": LARGA},
        "estado": 422,
        "contiene": "at most 500 characters",
    },
    {
        "id": "I-05",
        "descripcion": "Pregunta con tipo incorrecto (numero)",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": 12345},
        "estado": 422,
        "contiene": "valid string",
    },
    {
        "id": "I-06",
        "descripcion": "Cuerpo que no es JSON valido",
        "metodo": "POST",
        "ruta": "/consultas",
        "contenido": '{"pregunta": ',
        "estado": 422,
        "contiene": "JSON decode error",
    },
    {
        "id": "I-07",
        "descripcion": "Identificador de dataset mal formado (mayusculas)",
        "metodo": "GET",
        "ruta": "/datasets/ABC",
        "estado": 422,
        "contiene": "pattern",
    },
    {
        "id": "I-08",
        "descripcion": "Dataset bien formado pero inexistente",
        "metodo": "GET",
        "ruta": "/datasets/ventas_999",
        "estado": 404,
        "contiene": '"codigo":"no_encontrado"',
    },
    {
        "id": "I-09",
        "descripcion": "CA-02: archivo con extension distinta de .csv",
        "metodo": "POST",
        "ruta": "/datasets/perfilar",
        "files": {"archivo": ("notas.txt", b"a,b\n1,2\n3,4\n", "text/plain")},
        "estado": 422,
        "contiene": "extensión .csv",
    },
    {
        "id": "I-10",
        "descripcion": "CA-02: archivo CSV vacio",
        "metodo": "POST",
        "ruta": "/datasets/perfilar",
        "files": {"archivo": ("vacio.csv", b"", "text/csv")},
        "estado": 422,
        "contiene": "vacío",
    },
    {
        "id": "I-11",
        "descripcion": "CA-02: columna objetivo inexistente al perfilar",
        "metodo": "POST",
        "ruta": "/datasets/perfilar",
        "data": {"dataset_id": "iranian_churn", "objetivo": "NoExiste"},
        "estado": 422,
        "contiene": "no existe en el CSV",
    },
    {
        "id": "I-12",
        "descripcion": "Metodo HTTP no permitido en /consultas",
        "metodo": "GET",
        "ruta": "/consultas",
        "estado": 405,
        "contiene": '"codigo":"metodo_no_permitido"',
    },
    {
        "id": "I-13",
        "descripcion": "Ruta inexistente",
        "metodo": "GET",
        "ruta": "/ruta-inexistente",
        "estado": 404,
        "contiene": '"codigo":"no_encontrado"',
    },
]


def ejecutar_caso(cliente, caso: dict) -> tuple[bool, int, str]:
    """Envia el caso con cualquier cliente que tenga .request()."""
    if "contenido" in caso:
        r = cliente.request(
            caso["metodo"],
            caso["ruta"],
            content=caso["contenido"],
            headers={"Content-Type": "application/json"},
        )
    elif "files" in caso or "data" in caso:
        r = cliente.request(
            caso["metodo"],
            caso["ruta"],
            data=caso.get("data"),
            files=caso.get("files"),
        )
    else:
        r = cliente.request(
            caso["metodo"],
            caso["ruta"],
            json=caso.get("json"),
        )
    ok = r.status_code == caso["estado"] and caso["contiene"] in r.text
    return ok, r.status_code, r.text
