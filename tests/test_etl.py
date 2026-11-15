import json

from langchain_core.messages import AIMessage
import pandas as pd
import pytest

from src import etl
from test_agente import ModeloConHerramientasFalso


def test_cli_previsualiza_aplica_y_reproduce_sin_modificar_origen(tmp_path):
    original = etl.CSV.read_bytes()
    vista = tmp_path / "vista"
    salida = tmp_path / "salida"
    replica = tmp_path / "replica"
    etl.main(["analizar", "--salida", str(vista)])
    plan = vista / "plan_etl.json"
    assert {archivo.name for archivo in vista.iterdir()} == {"plan_etl.json", "informe_etl.md"}

    for destino in (salida, replica):
        etl.main(["aplicar", "--plan", str(plan), "--salida", str(destino)])

    nombre_csv = "iranian_churn_procesado.csv"
    datos = pd.read_csv(salida / nombre_csv)
    fuente, _ = etl.cargar_origen(etl.CSV)
    assert (salida / nombre_csv).read_bytes() == (replica / nombre_csv).read_bytes()
    assert etl.CSV.read_bytes() == original
    pd.testing.assert_series_equal(datos["Churn"], fuente["Churn"])
    pd.testing.assert_series_equal(datos["Charge Amount"], fuente["Charge Amount"])
    assert set(datos["particion"]) == {"entrenamiento", "prueba"}
    assert datos[["Tariff Plan_1", "Tariff Plan_2"]].sum(axis=1).eq(1).all()
    informe = (salida / "informe_etl.md").read_text(encoding="utf-8")
    assert "| Filas | 3150 | 3150 |" in informe
    assert "| Columnas de datos | 14 | 17 |" in informe
    assert "| Duplicados exactos adicionales | 300 | 300 |" in informe
    assert "Charge Amount" in informe and "0 / 11 / 7" in informe
    registro = json.loads((salida / "trazas_agente.jsonl").read_text(encoding="utf-8"))
    assert registro["sha256_plan"] == etl.huella_plan(etl.PlanETL.model_validate_json(plan.read_bytes()))

    with pytest.raises(SystemExit):
        etl.main(["aplicar", "--plan", str(plan), "--salida", str(salida)])


def test_variante_con_nulo_codigo_invalido_y_duplicado(tmp_path):
    tabla, _ = etl.cargar_origen(etl.CSV)
    tabla = tabla.astype({"Subscription Length": float})
    tabla.loc[0, "Subscription Length"] = float("nan")
    tabla.loc[1, "Tariff Plan"] = 91
    duplicados_antes_de_repetir = int(tabla.duplicated().sum())
    tabla = pd.concat([tabla, tabla.iloc[[1]]], ignore_index=True)
    ruta = tmp_path / "variante.csv"
    tabla.to_csv(ruta, index=False)
    tabla, huella = etl.cargar_origen(ruta)

    plan = etl.planificar(tabla, huella)
    copia, impacto = etl.ejecutar_plan(tabla, huella, plan)
    entrenamiento = tabla.loc[copia["particion"].eq("entrenamiento"), "Subscription Length"]
    assert copia.loc[0, "Subscription Length"] == entrenamiento.median()
    assert impacto["cambios"]["Subscription Length"]["filas_afectadas"] == 1
    assert copia["Subscription Length"].isna().sum() == 0
    assert copia["Tariff Plan"].eq(91).sum() == 2
    assert impacto["antes"]["duplicados_exactos_adicionales"] == duplicados_antes_de_repetir + 1
    assert impacto["despues"]["duplicados_exactos_adicionales"] == copia.drop(columns="particion").duplicated().sum()
    pd.testing.assert_series_equal(copia.iloc[1], copia.iloc[-1], check_names=False)
    assert copia.loc[1, "particion"] == copia.iloc[-1]["particion"]
    grupos = pd.util.hash_pandas_object(tabla.drop(columns="Churn"), index=False)
    assert copia["particion"].groupby(grupos).nunique().max() == 1


@pytest.mark.parametrize("cambio", ["objetivo", "huella", "falta_columna", "dominio"])
def test_cli_rechaza_plan_invalido_antes_de_crear_archivos(tmp_path, cambio):
    tabla, huella = etl.cargar_origen(etl.CSV)
    plan = etl.planificar(tabla, huella).model_dump()
    if cambio == "objetivo":
        next(d for d in plan["decisiones"] if d["columna"] == "Churn")["operacion"] = "imputar_mediana"
    elif cambio == "huella":
        plan["sha256_origen"] = "0" * 64
    elif cambio == "falta_columna":
        plan["decisiones"].pop()
    else:
        next(d for d in plan["decisiones"] if d["columna"] == "Charge Amount")["operacion"] = "conservar"
    archivo = tmp_path / "plan.json"
    archivo.write_text(json.dumps(plan), encoding="utf-8")
    salida = tmp_path / "salida"
    with pytest.raises(SystemExit) as error:
        etl.main(["aplicar", "--plan", str(archivo), "--salida", str(salida)])
    assert error.value.code == 1
    assert not salida.exists()


def test_agente_consulta_perfil_y_previsualiza_su_plan_sin_publicar_csv(tmp_path, monkeypatch):
    tabla, huella = etl.cargar_origen(etl.CSV)
    decisiones = [d.model_dump() for d in etl.planificar(tabla, huella).decisiones]
    modelo = ModeloConHerramientasFalso(responses=[
        AIMessage(content="", tool_calls=[{"name": "consultar_perfil_etl", "args": {}, "id": "perfil"}]),
        AIMessage(content="", tool_calls=[{
            "name": "previsualizar_plan_etl", "args": {"decisiones": decisiones}, "id": "vista",
        }]),
        AIMessage(content="Se codifican las categorías nominales y queda Charge Amount en revisión."),
    ])
    monkeypatch.setattr(etl, "crear_modelo", lambda: modelo)
    etl.main(["analizar", "--consultar", "--salida", str(tmp_path / "vista")])
    vista = tmp_path / "vista"
    plan = etl.PlanETL.model_validate_json((vista / "plan_etl.json").read_bytes())
    traza = json.loads((vista / "trazas_agente.jsonl").read_text(encoding="utf-8"))
    assert [paso["herramienta"] for paso in traza["acciones"]] == ["consultar_perfil_etl", "previsualizar_plan_etl"]
    perfil = json.loads(traza["acciones"][0]["observacion"])
    assert next(c for c in perfil["columnas"] if c["nombre"] == "Tariff Plan")["tipo_logico"] == "categórico nominal"
    assert traza["sha256_plan"] == etl.huella_plan(plan)
    assert plan.origen_decisiones == "agente"
    assert not (vista / "iranian_churn_procesado.csv").exists()
