import json

from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage, HumanMessage

from src.agente import construir_agente, construir_agente_con_memoria, construir_herramientas
from src.demo import texto_salida_agente


class ModeloConHerramientasFalso(FakeMessagesListChatModel):
    def bind_tools(self, tools, **kwargs):
        return self


def test_herramientas_calculan_datos_reales_y_devuelven_texto():
    perfil, balance = construir_herramientas()
    datos = json.loads(perfil.invoke({"dataset_id": "iranian_churn"}))
    assert datos["filas"] == 3150 and "objetivo" not in datos
    datos = json.loads(balance.invoke({"dataset_id": "iranian_churn"}))
    assert datos["conteos"] == {"0": 2655, "1": 495}


def test_herramientas_no_aceptan_rutas_ni_otro_objetivo():
    perfil, balance = construir_herramientas()
    assert "No se pudo" in perfil.invoke({"dataset_id": "../../.env"})
    assert "No se pudo" in balance.invoke({"dataset_id": "iranian_churn", "columna_objetivo": "Age"})


def test_ciclo_del_agente_conserva_observacion_y_traza():
    modelo = ModeloConHerramientasFalso(responses=[
        AIMessage(content="", tool_calls=[{"name": "calcular_balance_objetivo", "args": {"dataset_id": "iranian_churn"}, "id": "llamada-1"}]),
        AIMessage(content="Hay 495 abandonos."),
    ])
    resultado = construir_agente(modelo).invoke({"entrada": "calcula balance"})
    accion, observacion = resultado["intermediate_steps"][0]
    assert accion.tool == "calcular_balance_objetivo"
    assert json.loads(observacion)["conteos"]["1"] == 495
    assert resultado["output"] == "Hay 495 abandonos."


def test_pregunta_general_no_necesita_herramientas():
    modelo = ModeloConHerramientasFalso(responses=[AIMessage(content="ETL significa extraer, transformar y cargar.")])
    assert construir_agente(modelo).invoke({"entrada": "qué es ETL"})["intermediate_steps"] == []


def test_salida_en_bloques_conserva_solo_texto():
    assert texto_salida_agente([{"type": "text", "text": "Resultado calculado."}]) == "Resultado calculado."
    assert texto_salida_agente("Texto simple.") == "Texto simple."


def test_herramienta_de_balance_aplica_el_argumento_estructurado():
    _, balance = construir_herramientas()
    argumentos = {"dataset_id": "iranian_churn"}
    completo = json.loads(balance.invoke(argumentos))
    solo_conteos = json.loads(balance.invoke({**argumentos, "incluir_porcentajes": False}))
    assert completo["porcentajes"] == {"0": 84.2857, "1": 15.7143}
    assert solo_conteos["conteos"] == completo["conteos"]
    assert "porcentajes" not in solo_conteos


def test_agente_recuerda_turnos_y_aisla_historiales():
    entradas_modelo = []

    class CapturarEntradas(BaseCallbackHandler):
        def on_chat_model_start(self, serialized, messages, **kwargs):
            entradas_modelo.extend(messages)

    modelo = ModeloConHerramientasFalso(responses=[
        AIMessage(content=[{"type": "text", "text": "Revisemos Iranian Churn."}]),
        AIMessage(content="", tool_calls=[{
            "name": "calcular_balance_objetivo",
            "args": {"dataset_id": "iranian_churn", "incluir_porcentajes": False},
            "id": "seguimiento",
        }]),
        AIMessage(content="Hay 495 abandonos."),
        AIMessage(content="¿Qué dataset quieres revisar?"),
    ])
    agente = construir_agente_con_memoria(modelo)
    captura = CapturarEntradas()
    primera = {"configurable": {"session_id": "primera"}, "callbacks": [captura]}
    segunda = {"configurable": {"session_id": "segunda"}, "callbacks": [captura]}
    agente.invoke({"entrada": "Hablemos de Iranian Churn."}, primera)
    resultado = agente.invoke({"entrada": "¿Cuántos abandonos hay ahí?"}, primera)
    agente.invoke({"entrada": "¿Cuántos abandonos hay ahí?"}, segunda)

    historial = entradas_modelo[1][1:3]
    assert historial == [
        HumanMessage(content="Hablemos de Iranian Churn."),
        AIMessage(content="Revisemos Iranian Churn."),
    ]
    accion, observacion = resultado["intermediate_steps"][0]
    assert accion.tool == "calcular_balance_objetivo"
    assert json.loads(observacion)["conteos"]["1"] == 495
    assert "porcentajes" not in json.loads(observacion)
    assert entradas_modelo[-1][1:] == [HumanMessage(content="¿Cuántos abandonos hay ahí?")]
