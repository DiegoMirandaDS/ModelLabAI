"""Consulta el corpus técnico indexado y responde con citas verificables."""

import argparse
import json
from pathlib import Path
import re
from time import perf_counter

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.output_parsers import StrOutputParser

from src.orquestacion import crear_modelo, validar_salida
from src.rag_indice import ErrorIndice, Fragmento, INDICE, abrir_coleccion, crear_embeddings, modelo_configurado
from src.rag_medicion import guardar_medicion
from src.rag_prompts import ARCHIVO_GOBERNANZA, V1, prompt_activo
from src.rag_trazas import filtrar_fragmentos, iniciar_traza, registrar_consumo, registrar_evento

TRAZA_RAG = Path("salidas/rag/trazas.jsonl")

SIN_EVIDENCIA = "El corpus no contiene evidencia suficiente para responder."
MARCADORES_CITA = re.compile(r"\[\s*(\d+(?:\s*[,;]\s*\d+)*)\s*\]")



def buscar(coleccion, vector, k):
    cantidad = min(k, coleccion.count())
    if cantidad == 0:
        return []
    resultados = coleccion.query(query_embeddings=[vector], n_results=cantidad, include=["documents", "metadatas"])
    return [
        Fragmento(identificador, texto, metadata["fuente"], metadata["seccion"])
        for identificador, texto, metadata in zip(
            resultados["ids"][0], resultados["documents"][0], resultados["metadatas"][0], strict=True
        )
    ]


def mensajes_y_citas(pregunta, fragmentos, prompt=V1):
    contexto = []
    citas = {}
    for numero, fragmento in enumerate(fragmentos, start=1):
        contexto.append(f"[{numero}] {fragmento.fuente}\n{fragmento.texto}")
        citas[numero] = {"fuente": fragmento.fuente, "seccion": fragmento.seccion, "id": fragmento.id}
    texto = "\n\n".join(contexto)
    return [
        SystemMessage(content=prompt.texto),
        HumanMessage(content=f"<fragmentos>\n{texto}\n</fragmentos>\n\nPregunta: {pregunta}"),
    ], citas


def interpretar_respuesta(respuesta, citas):
    usadas = set()

    def separar_marcadores(grupo):
        numeros = [int(numero) for numero in re.split(r"\s*[,;]\s*", grupo[1])]
        usadas.update(numeros)
        return " ".join(f"[{numero}]" for numero in numeros)

    normalizada = MARCADORES_CITA.sub(separar_marcadores, respuesta)
    if not usadas or not usadas <= citas.keys():
        return {"estado": "sin_evidencia", "respuesta": SIN_EVIDENCIA, "citas": {}}
    return {"estado": "ok", "respuesta": normalizada, "citas": {numero: citas[numero] for numero in sorted(usadas)}}


def ejecutar_consulta(pregunta, k, coleccion, embeddings, modelo, *, traza=None, prompt=V1):
    if not pregunta.strip() or k < 1:
        raise ValueError("Escribe una pregunta y usa un valor de k positivo.")
    with iniciar_traza(traza) as trace_id:
        registrar_evento("inicio_consulta", k=k, caracteres_pregunta=len(pregunta), prompt_sha256=prompt.huella)
        try:
            resultado, medicion = procesar_consulta(pregunta, k, coleccion, embeddings, modelo, prompt)
        except Exception as error:
            registrar_evento("consulta_fallida", clase_error=type(error).__name__)
            raise
        registrar_evento("fin_consulta", estado=resultado["estado"], citas=len(resultado["citas"]))
    return resultado, {"trace_id": trace_id, **medicion}


def procesar_consulta(pregunta, k, coleccion, embeddings, modelo, prompt):
    inicio = perf_counter()
    vector = embeddings.embed_query(pregunta)
    fin_embedding = perf_counter()
    registrar_evento("embedding_consulta", dimensiones=len(vector))
    fragmentos = buscar(coleccion, vector, k)
    fin_busqueda = perf_counter()
    registrar_evento("recuperacion", recuperados=len(fragmentos))
    limpios = filtrar_fragmentos(fragmentos)
    fin_filtrado = perf_counter()
    registrar_evento("contexto_filtrado", utilizables=len(limpios), descartados=len(fragmentos) - len(limpios))

    uso = {}
    if limpios:
        mensajes, citas = mensajes_y_citas(pregunta, limpios, prompt)
        mensaje = modelo.invoke(mensajes)
        registrar_consumo(mensaje)
        uso = mensaje.usage_metadata or {}
        resultado = interpretar_respuesta(StrOutputParser().invoke(validar_salida(mensaje)), citas)
    else:
        resultado = interpretar_respuesta("INSUFICIENTE", {})
    fin = perf_counter()
    medicion = {
        "tiempos_ms": {
            "embedding": round((fin_embedding - inicio) * 1000, 3),
            "busqueda": round((fin_busqueda - fin_embedding) * 1000, 3),
            "filtrado": round((fin_filtrado - fin_busqueda) * 1000, 3),
            "generacion": round((fin - fin_filtrado) * 1000, 3) if limpios else 0,
        },
        "tiempo_total_ms": round((fin - inicio) * 1000, 3),
        "tokens_generacion": uso,
        "fragmentos_recuperados": len(fragmentos),
        "fragmentos_utilizados": len(limpios),
    }
    return resultado, medicion


def consultar(pregunta, k, coleccion, embeddings, modelo):
    resultado, _ = ejecutar_consulta(pregunta, k, coleccion, embeddings, modelo)
    return resultado


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pregunta")
    parser.add_argument("--k", type=int, default=3)
    parser.add_argument("--indice", type=Path, default=INDICE)
    parser.add_argument("--registro", type=Path, help="Agrega la medición de esta consulta a un archivo JSONL")
    parser.add_argument("--traza", type=Path, default=TRAZA_RAG, help="Archivo JSONL de eventos operativos")
    parser.add_argument("--gobernanza", type=Path, default=ARCHIVO_GOBERNANZA, help="Registro de prompts aprobados")
    args = parser.parse_args()
    if not args.pregunta.strip() or args.k < 1:
        parser.error("Escribe una pregunta y usa un valor de k positivo.")
    try:
        modelo_embedding = modelo_configurado()
        coleccion = abrir_coleccion(args.indice, modelo_embedding)
        embeddings = crear_embeddings(modelo_embedding)
        modelo = crear_modelo()
        resultado, medicion = ejecutar_consulta(
            args.pregunta, args.k, coleccion, embeddings, modelo, traza=args.traza,
            prompt=prompt_activo(args.gobernanza),
        )
        if args.registro:
            guardar_medicion(args.registro, args.pregunta, args.k, resultado, medicion, embeddings, modelo.model)
    except ErrorIndice as error:
        parser.exit(1, f"{error}\n")
    except Exception as error:
        parser.exit(1, f"No se pudo completar la consulta ({type(error).__name__}).\n")
    print(json.dumps(resultado, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
