import json
from unittest.mock import Mock

import pytest

from src.rag_medicion import estimar_costos, guardar_medicion


def test_registro_mide_ambos_modelos_y_omite_texto_crudo(tmp_path):
    embeddings = Mock()
    embeddings.model = "models/gemini-embedding-001"
    embeddings.client.models.count_tokens.return_value.total_tokens = 10
    pregunta = "Pregunta de prueba para verificar privacidad"
    ruta = tmp_path / "registro.jsonl"
    medicion = {
        "fragmentos_recuperados": 3, "tiempos_ms": {"embedding": 10, "busqueda": 1, "generacion": 20},
        "tiempo_total_ms": 31, "tokens_generacion": {"input_tokens": 200, "output_tokens": 50},
    }
    guardar_medicion(ruta, pregunta, 3, {"estado": "ok"}, medicion, embeddings, "gemini-3.5-flash-lite")
    texto = ruta.read_text()
    assert pregunta not in texto
    registro = json.loads(texto)
    assert registro["tokens"]["embedding_contado"] == 10
    assert registro["costo_estimado_usd"]["total"] == pytest.approx((10 * .15 + 200 * .30 + 50 * 2.50) / 1e6)


def test_tarifa_desconocida_no_produce_un_total_falso():
    costos = estimar_costos("modelo-desconocido", "gemini-embedding-001", {}, 10, hubo_generacion=True)
    assert costos["total"] is None
    assert costos["generacion"] is None
    assert costos["embedding_consulta"] > 0
