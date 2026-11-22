"""Mide consumo y estima costo estándar público, en USD por consulta."""

from datetime import datetime, timezone
from hashlib import sha256
import json

from google.genai.errors import APIError
from httpx import HTTPError

FUENTE_TARIFAS = "https://ai.google.dev/gemini-api/docs/pricing"
TARIFAS_GENERACION = {"gemini-3.5-flash-lite": (0.30, 2.50)}
TARIFAS_EMBEDDING = {"gemini-embedding-001": 0.15}


def estimar_costos(modelo_generacion, modelo_embedding, uso, tokens_embedding, hubo_generacion):
    tarifas = TARIFAS_GENERACION.get(modelo_generacion)
    precio_embedding = TARIFAS_EMBEDDING.get(modelo_embedding)
    entrada = uso.get("input_tokens")
    salida = uso.get("output_tokens")
    generacion = None
    if not hubo_generacion:
        generacion = 0
    elif tarifas is not None and entrada is not None and salida is not None:
        generacion = (entrada * tarifas[0] + salida * tarifas[1]) / 1_000_000
    embedding = None
    if precio_embedding is not None and tokens_embedding is not None:
        embedding = tokens_embedding * precio_embedding / 1_000_000
    total = embedding + generacion if embedding is not None and generacion is not None else None
    return {
        "generacion": generacion,
        "embedding_consulta": embedding,
        "total": total,
        "usd_por_millon_generacion": tarifas,
        "usd_por_millon_embedding": precio_embedding,
        "tarifa": "estandar_publica_estimada",
        "fuente": FUENTE_TARIFAS,
    }


def guardar_medicion(ruta, pregunta, k, resultado, medicion, embeddings, modelo_generacion):
    nombre_embedding = embeddings.model.removeprefix("models/")
    nombre_generacion = modelo_generacion.removeprefix("models/")
    try:
        tokens_embedding = embeddings.client.models.count_tokens(
            model=embeddings.model, contents=pregunta
        ).total_tokens
    except (APIError, HTTPError):
        tokens_embedding = None
    registro = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "pregunta_sha256": sha256(pregunta.encode("utf-8")).hexdigest(),
        "k": k,
        "estado": resultado["estado"],
        "modelo_embedding": nombre_embedding,
        "modelo_generacion": nombre_generacion,
        "fragmentos_recuperados": medicion["fragmentos_recuperados"],
        "tiempos_ms": medicion["tiempos_ms"],
        "tiempo_total_ms": medicion["tiempo_total_ms"],
        "tokens": {"generacion_reportada": medicion["tokens_generacion"], "embedding_contado": tokens_embedding},
        "costo_estimado_usd": estimar_costos(
            nombre_generacion, nombre_embedding, medicion["tokens_generacion"], tokens_embedding,
            hubo_generacion=medicion.get("fragmentos_utilizados", medicion["fragmentos_recuperados"]) > 0,
        ),
    }
    if "trace_id" in medicion:
        registro["trace_id"] = medicion["trace_id"]
        registro["fragmentos_utilizados"] = medicion["fragmentos_utilizados"]
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with ruta.open("a", encoding="utf-8") as archivo:
        archivo.write(json.dumps(registro, ensure_ascii=False) + "\n")
    return registro
