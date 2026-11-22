from unittest.mock import Mock

from src.rag_evaluacion import PREGUNTAS, cargar_preguntas, evaluar
from src.rag_indice import CORPUS, Fragmento, abrir_coleccion, cargar_corpus, indexar


def test_las_etiquetas_existen_en_el_corpus():
    ids = [fragmento.id for fragmento in cargar_corpus(CORPUS)]
    coleccion = Mock()
    coleccion.get.return_value = {"ids": ids}
    assert len(cargar_preguntas(PREGUNTAS, coleccion)) == 10


def test_precision_y_exhaustividad_usan_sus_denominadores(tmp_path):
    coleccion = abrir_coleccion(tmp_path, "prueba", crear=True)
    embeddings = Mock()
    embeddings.embed_documents.return_value = [[1.0, i * 0.1] for i in range(5)]
    embeddings.embed_query.return_value = [1.0, 0.0]
    indexar([Fragmento(str(i), f"Texto {i}", "corpus.md", "Sección") for i in range(5)], coleccion, embeddings)
    resultado = evaluar([{"id": "uno", "pregunta": "Consulta", "relevantes": ["0", "4"]}], coleccion, embeddings)
    assert resultado["3"]["precision_media"] == 1 / 3
    assert resultado["3"]["exhaustividad_media"] == 1 / 2
    assert resultado["5"]["precision_media"] == 2 / 5
    assert resultado["5"]["exhaustividad_media"] == 1
    embeddings.embed_query.assert_called_once_with("Consulta")
