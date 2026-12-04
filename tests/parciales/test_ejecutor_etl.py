"""Pruebas parciales y de contrato para src/ejecutor_etl.py, preferencias y endpoints /etl/*."""

from __future__ import annotations

import json

from fastapi.testclient import TestClient
import pandas as pd
import pytest

from servicio.main import app
from src.ejecutor_etl import aplicar_plan_etl
from src.perfilador_generico import ErrorCSV

CSV_SUCIO = (
    "customer_id,edad,plan,segmento,churned\n"
    "C01,29,basico,A,0\n"
    "C02,,premium,B,1\n"
    "C03,44,,A,0\n"
    "C04,35,premium,C,1\n"
    "C04,35,premium,C,1\n"
    "C05,50,basico,A,\n"
).encode("utf-8")


def test_aplicar_plan_etl_no_modifica_original_y_resuelve_nulos():
    df_orig = pd.DataFrame(
        {
            "customer_id": ["C1", "C2", "C3", "C4", "C4"],
            "edad": [20.0, None, 40.0, 30.0, 30.0],
            "plan": ["basico", "premium", None, "basico", "basico"],
            "pais": ["CL", "MX", "CL", "CO", "CO"],
            "churned": [0, 1, 0, 1, 1],
        }
    )
    copia_check = df_orig.copy(deep=True)

    res = aplicar_plan_etl(
        tabla=df_orig,
        dataset_id="demo_etl",
        objetivo="churned",
        operaciones=[
            {"columna": "customer_id", "operacion": "eliminar"},
            {"columna": "edad", "operacion": "imputar_mediana"},
            {"columna": "plan", "operacion": "codificar_indicadores"},
            {"columna": "pais", "operacion": "codificar_frecuencia"},
            {"columna": "churned", "operacion": "conservar"},
        ],
        eliminar_duplicados_exactos=True,
        eliminar_objetivo_nulo=True,
        generar_exportables=True,
    )

    pd.testing.assert_frame_equal(df_orig, copia_check)
    assert res["archivo_original_intacto"] is True
    assert res["filas_antes"] == 5
    assert res["filas_despues"] == 4
    assert res["duplicados_eliminados"] == 1
    assert res["nulos_despues"] == 0
    assert "customer_id" not in res["columnas_resultantes"]
    assert any(c.startswith("plan__") for c in res["columnas_resultantes"])
    assert "def ejecutar_etl" in res["script_python"]
    assert "churned" in res["csv_limpio"]


def test_rechaza_eliminar_objetivo():
    df = pd.DataFrame({"x": [1, 2], "y": [0, 1]})
    with pytest.raises(ErrorCSV) as err:
        aplicar_plan_etl(
            tabla=df,
            dataset_id="t",
            objetivo="y",
            operaciones=[{"columna": "y", "operacion": "eliminar"}],
        )
    assert err.value.campo == "operaciones"


def test_endpoints_etl_y_preferencias(monkeypatch, tmp_path):
    monkeypatch.setenv("API_TRAZAS_PATH", str(tmp_path / "trazas_etl.jsonl"))
    monkeypatch.setenv("MODELO", "simulado")
    cliente = TestClient(app, raise_server_exceptions=False)

    # 1. Perfilar CSV sucio
    r_perf = cliente.post(
        "/datasets/perfilar",
        files={"archivo": ("clientes_sucio.csv", CSV_SUCIO, "text/csv")},
        data={"objetivo": "churned"},
    )
    assert r_perf.status_code == 200
    perfil = r_perf.json()
    assert len(perfil["muestra_filas"]) == 6

    # 2. Recomendar con preferencias del usuario
    r_rec = cliente.post(
        "/recomendar",
        json={
            "perfil": perfil,
            "objetivo": "churned",
            "mensaje": "Priorizar deteccion de abandono",
            "preferencias": {
                "prioridad_negocio": "recall",
                "columnas_excluidas": ["segmento"],
                "excluir_identificadores": True,
                "conservar_duplicados": False,
            },
        },
    )
    assert r_rec.status_code == 200
    rec = r_rec.json()
    ops_por_col = {p["columna"]: p["operacion"] for p in rec["plan_etl"]}
    assert ops_por_col["segmento"] == "eliminar"
    assert "Recall" in rec["estrategia_modelado"]["metricas_primarias"][0]

    # 3. Previsualizar ETL
    plan = {
        "objetivo": "churned",
        "operaciones": [{"columna": p["columna"], "operacion": p["operacion"]} for p in rec["plan_etl"]],
        "eliminar_duplicados_exactos": True,
        "eliminar_objetivo_nulo": True,
        "aprobacion_explicita": False,
    }
    r_prev = cliente.post(
        "/etl/previsualizar",
        files={"archivo": ("clientes_sucio.csv", CSV_SUCIO, "text/csv")},
        data={"plan_json": json.dumps(plan)},
    )
    assert r_prev.status_code == 200
    prev = r_prev.json()
    assert prev["filas_objetivo_nulo_eliminadas"] == 1
    assert prev["duplicados_eliminados"] == 1
    assert prev["nulos_despues"] == 0
    assert "csv_limpio" not in prev

    # 4. Ejecutar ETL sin aprobacion explicita -> 422
    r_sin_aprobar = cliente.post(
        "/etl/ejecutar",
        files={"archivo": ("clientes_sucio.csv", CSV_SUCIO, "text/csv")},
        data={"plan_json": json.dumps(plan)},
    )
    assert r_sin_aprobar.status_code == 422

    # 5. Ejecutar ETL con aprobacion explicita -> 200 + CSV + script
    plan["aprobacion_explicita"] = True
    r_exec = cliente.post(
        "/etl/ejecutar",
        files={"archivo": ("clientes_sucio.csv", CSV_SUCIO, "text/csv")},
        data={"plan_json": json.dumps(plan)},
    )
    assert r_exec.status_code == 200
    ejec = r_exec.json()
    assert ejec["nombre_archivo_limpio"].endswith("_limpio.csv")
    assert "def ejecutar_etl" in ejec["script_python"]
    assert len(ejec["csv_limpio"].splitlines()) == 5  # header + 4 filas limpias
