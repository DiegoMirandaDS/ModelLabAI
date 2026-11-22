from unittest.mock import Mock

import pytest
from langchain_core.messages import AIMessage

from src.rag import buscar, consultar, interpretar_respuesta, mensajes_y_citas
from src.rag_indice import Fragmento, abrir_coleccion, indexar


@pytest.fixture
def indice(tmp_path):
    coleccion = abrir_coleccion(tmp_path, "prueba", crear=True)
    embeddings = Mock()
    embeddings.embed_documents.return_value = [[1.0, 0.0], [0.0, 1.0]]
    embeddings.embed_query.return_value = [1.0, 0.0]
    indexar([
        Fragmento("etl#uno:1", "Usa solo entrenamiento para ajustar imputación.", "etl.md", "Imputación"),
        Fragmento("ml#uno:1", "Mide la precisión de la clase positiva.", "ml.md", "Métricas"),
    ], coleccion, embeddings)
    return coleccion, embeddings


def test_busqueda_semantica_y_prompt_con_fuente(indice):
    coleccion, _ = indice
    assert buscar(coleccion, [1.0, 0.0], 1)[0].fuente == "etl.md"
    assert buscar(coleccion, [0.0, 1.0], 1)[0].fuente == "ml.md"
    mensajes, citas = mensajes_y_citas("¿Cómo imputo?", buscar(coleccion, [1.0, 0.0], 4))
    assert mensajes[-1].content.endswith("Pregunta: ¿Cómo imputo?")
    assert list(citas) == [1, 2]
    assert citas[1]["fuente"] == "etl.md"


@pytest.mark.parametrize("texto,estado", [
    ("Ajusta con entrenamiento [1].", "ok"),
    ("INSUFICIENTE", "sin_evidencia"),
    ("Respuesta sin fuente.", "sin_evidencia"),
    ("Fuente inexistente [2].", "sin_evidencia"),
])
def test_consulta_acepta_solo_citas_del_contexto(indice, texto, estado):
    coleccion, embeddings = indice
    modelo = Mock()
    modelo.invoke.return_value = AIMessage(content=texto)
    resultado = consultar("¿Cómo imputo?", 1, coleccion, embeddings, modelo)
    assert resultado["estado"] == estado
    assert resultado["citas"] == (
        {1: {"fuente": "etl.md", "seccion": "Imputación", "id": "etl#uno:1"}} if estado == "ok" else {}
    )

def test_normaliza_citas_agrupadas_con_las_dos_fuentes():
    citas = {1: {"fuente": "etl.md"}, 2: {"fuente": "ml.md"}}
    resultado = interpretar_respuesta("Aplicar la regla [1, 2].", citas)
    assert resultado == {"estado": "ok", "respuesta": "Aplicar la regla [1] [2].", "citas": citas}


def test_rechaza_cita_agrupada_con_fuente_fuera_del_contexto():
    citas = {1: {"fuente": "etl.md"}, 2: {"fuente": "ml.md"}}
    resultado = interpretar_respuesta("Aplicar la regla [1]. Otra afirmación [2, 9].", citas)
    assert resultado["estado"] == "sin_evidencia"
    assert resultado["citas"] == {}
