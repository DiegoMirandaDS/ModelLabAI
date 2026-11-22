from unittest.mock import Mock

from langchain_core.messages import AIMessage

from src.rag import ejecutar_consulta
from src.rag_indice import Fragmento, abrir_coleccion, indexar
from src.rag_prompts import V1, V2, prompt_activo
from src.rag_supervision import abrir_supervision, proponer, resolver


def test_supervision_persiste_y_aplica_solo_la_version_aprobada(tmp_path):
    ruta = tmp_path / "gobernanza.sqlite3"
    assert prompt_activo(ruta) == V1
    assert V1.huella != V2.huella
    with abrir_supervision(ruta) as (grafo, conexion):
        pendiente = proponer(grafo, conexion, V2)
        assert pendiente["__interrupt__"][0].value["huella"] == V2.huella
        assert pendiente["__interrupt__"][0].value["base"]["huella"] == V1.huella
        assert "+Si una afirmación" in pendiente["__interrupt__"][0].value["diff"]
    assert prompt_activo(ruta) == V1

    with abrir_supervision(ruta) as (grafo, _):
        rechazo = resolver(grafo, pendiente["id_propuesta"], False)
    assert rechazo["estado"] == "rechazada"
    assert prompt_activo(ruta) == V1

    with abrir_supervision(ruta) as (grafo, conexion):
        pendiente = proponer(grafo, conexion, V2)
    with abrir_supervision(ruta) as (grafo, _):
        aprobacion = resolver(grafo, pendiente["id_propuesta"], True)
        assert resolver(grafo, pendiente["id_propuesta"], False) == aprobacion
    assert aprobacion["estado"] == "activada"
    activa = prompt_activo(ruta)
    assert activa == V2

    coleccion = abrir_coleccion(tmp_path / "indice", "prueba", crear=True)
    embeddings = Mock()
    embeddings.embed_documents.return_value = [[1.0, 0.0]]
    embeddings.embed_query.return_value = [1.0, 0.0]
    indexar([Fragmento("a:1", "Usa entrenamiento para la imputación.", "a.md", "ETL")], coleccion, embeddings)
    modelo = Mock()
    modelo.invoke.return_value = AIMessage(content="Usa entrenamiento [1].")
    resultado, _ = ejecutar_consulta("¿Cómo imputar?", 1, coleccion, embeddings, modelo, prompt=activa)
    assert resultado["estado"] == "ok"
    assert modelo.invoke.call_args.args[0][0].content == V2.texto


def test_propuesta_obsoleta_no_reemplaza_una_revision_mas_reciente(tmp_path):
    ruta = tmp_path / "gobernanza.sqlite3"
    with abrir_supervision(ruta) as (grafo, conexion):
        primera = proponer(grafo, conexion, V2)["id_propuesta"]
        segunda = proponer(grafo, conexion, V2)["id_propuesta"]
        resolver(grafo, primera, True)
        volver = proponer(grafo, conexion, V1)["id_propuesta"]
        resolver(grafo, volver, True)
        assert resolver(grafo, segunda, True)["estado"] == "obsoleta"
    assert prompt_activo(ruta) == V1
