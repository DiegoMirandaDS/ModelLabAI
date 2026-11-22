from unittest.mock import Mock

import pytest

from src.rag_indice import CORPUS, ErrorIndice, Fragmento, abrir_coleccion, cargar_corpus, indexar


def test_corpus_conserva_secciones_y_fuentes():
    fragmentos = cargar_corpus(CORPUS)
    assert {f.fuente for f in fragmentos} == {ruta.name for ruta in CORPUS.glob("*.md")}
    assert len({f.id for f in fragmentos}) == len(fragmentos)
    for fragmento in fragmentos:
        documento = (CORPUS / fragmento.fuente).read_text(encoding="utf-8")
        assert fragmento.texto.split("\n\n", 1)[1] in documento


def test_indice_actualiza_solo_fragmentos_cambiados_y_retira_eliminados(tmp_path):
    coleccion = abrir_coleccion(tmp_path, "prueba", crear=True)
    embeddings = Mock()
    base = cargar_corpus(CORPUS)
    embeddings.embed_documents.side_effect = lambda textos: [[1.0, 0.0] for _ in textos]
    assert indexar(base, coleccion, embeddings)["agregados"] == len(base)
    coleccion = abrir_coleccion(tmp_path, "prueba")
    embeddings.reset_mock()
    assert indexar(base, coleccion, embeddings)["actualizados"] == 0
    embeddings.embed_documents.assert_not_called()

    anterior = base[0]
    editado = Fragmento(anterior.id, "Sección modificada", anterior.fuente, anterior.seccion)
    nuevo = Fragmento("nuevo#uno:1", "Sección nueva", "nuevo.md", "Uno")
    cambios = [editado, nuevo, *base[2:]]
    assert indexar(cambios, coleccion, embeddings) == {
        "fragmentos": len(base), "agregados": 1, "actualizados": 1, "retirados": 1,
    }
    embeddings.embed_documents.assert_called_once_with([editado.texto, nuevo.texto])
    assert coleccion.get(ids=[base[1].id])["ids"] == []
    with pytest.raises(ErrorIndice, match="otro modelo"):
        abrir_coleccion(tmp_path, "otro", crear=True)
    assert abrir_coleccion(tmp_path, "prueba").count() == len(base)


def test_fallo_de_embeddings_conserva_indice_previo(tmp_path):
    coleccion = abrir_coleccion(tmp_path, "prueba", crear=True)
    embeddings = Mock()
    embeddings.embed_documents.return_value = [[1.0, 0.0]]
    original = Fragmento("a#uno:1", "Original", "a.md", "Uno")
    indexar([original], coleccion, embeddings)
    embeddings.embed_documents.side_effect = RuntimeError("Fallo de prueba")
    with pytest.raises(RuntimeError):
        indexar([Fragmento("b#uno:1", "Nuevo", "b.md", "Uno")], coleccion, embeddings)
    assert coleccion.get()["ids"] == [original.id]
