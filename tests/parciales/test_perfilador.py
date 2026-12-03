"""Pruebas parciales aisladas de src/perfilador_generico.py."""

import pytest

from src.perfilador_generico import ErrorCSV, perfilar_csv_bytes

CSV_PRUEBA = (
    "id_cli,edad,plan,abandono\n"
    "U1,30,basico,0\n"
    "U2,,premium,1\n"
    "U3,42,basico,0\n"
    "U4,27,premium,1\n"
).encode("utf-8")


def test_perfila_csv_valido_con_nulos_y_categoricas():
    perfil = perfilar_csv_bytes(CSV_PRUEBA, nombre_archivo="muestra.csv", objetivo="abandono")
    assert perfil["filas"] == 4
    assert perfil["columnas_total"] == 4
    tipos = {c["nombre"]: c["tipo_logico"] for c in perfil["columnas"]}
    assert tipos["id_cli"] == "posible_identificador"
    assert tipos["plan"] == "categorica"
    assert tipos["abandono"] == "objetivo"


def test_rechaza_extension_no_csv():
    with pytest.raises(ErrorCSV) as err:
        perfilar_csv_bytes(CSV_PRUEBA, nombre_archivo="muestra.txt")
    assert err.value.campo == "archivo"


def test_rechaza_objetivo_inexistente():
    with pytest.raises(ErrorCSV) as err:
        perfilar_csv_bytes(CSV_PRUEBA, nombre_archivo="muestra.csv", objetivo="NoExiste")
    assert err.value.campo == "objetivo"


def test_contrato_perfil_tiene_claves_obligatorias():
    perfil = perfilar_csv_bytes(CSV_PRUEBA, nombre_archivo="muestra.csv")
    for clave in ("dataset_id", "sha256_csv", "filas", "columnas_total", "duplicados_exactos", "objetivo", "columnas"):
        assert clave in perfil
    assert isinstance(perfil["columnas"], list)
    assert isinstance(perfil["objetivo"], dict)
