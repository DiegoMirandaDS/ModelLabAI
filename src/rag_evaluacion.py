"""Mide precisión y exhaustividad del recuperador con etiquetas del corpus."""

import argparse
import json
from pathlib import Path
from statistics import mean

from src.datos import RAIZ
from src.rag import buscar
from src.rag_indice import ErrorIndice, INDICE, abrir_coleccion, crear_embeddings, modelo_configurado

PREGUNTAS = RAIZ / "docs" / "evidencias" / "bloque-27-preguntas.json"
VALORES_K = (3, 5)


def cargar_preguntas(ruta, coleccion):
    preguntas = json.loads(ruta.read_text(encoding="utf-8"))
    existentes = set(coleccion.get(include=[])["ids"])
    if not 8 <= len(preguntas) <= 15 or len({caso["id"] for caso in preguntas}) != len(preguntas):
        raise ValueError("Se requieren entre 8 y 15 casos con identificadores únicos.")
    for caso in preguntas:
        relevantes = set(caso["relevantes"])
        if not caso["pregunta"].strip() or not relevantes or relevantes - existentes:
            raise ValueError(f"Pregunta vacía o etiquetas fuera del índice en {caso['id']}.")
    return preguntas


def evaluar(preguntas, coleccion, embeddings):
    resultados = {str(k): [] for k in VALORES_K}
    for caso in preguntas:
        orden = [f.id for f in buscar(coleccion, embeddings.embed_query(caso["pregunta"]), max(VALORES_K))]
        relevantes = set(caso["relevantes"])
        for k in VALORES_K:
            recuperados = orden[:k]
            aciertos = len(relevantes.intersection(recuperados))
            resultados[str(k)].append({
                "id": caso["id"],
                "recuperados": recuperados,
                "precision": aciertos / k,
                "exhaustividad": aciertos / len(relevantes),
            })
    return {
        k: {
            "precision_media": mean(caso["precision"] for caso in casos),
            "exhaustividad_media": mean(caso["exhaustividad"] for caso in casos),
            "casos": casos,
        }
        for k, casos in resultados.items()
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preguntas", type=Path, default=PREGUNTAS)
    parser.add_argument("--indice", type=Path, default=INDICE)
    parser.add_argument("--salida", type=Path)
    parser.add_argument("--verificar-repetibilidad", action="store_true")
    args = parser.parse_args()
    try:
        nombre_modelo = modelo_configurado()
        coleccion = abrir_coleccion(args.indice, nombre_modelo)
        preguntas = cargar_preguntas(args.preguntas, coleccion)
        embeddings = crear_embeddings(nombre_modelo)
        resultados = evaluar(preguntas, coleccion, embeddings)
        repetible = evaluar(preguntas, coleccion, embeddings) == resultados if args.verificar_repetibilidad else None
        if repetible is False:
            parser.exit(1, "La segunda evaluación devolvió resultados distintos.\n")
        datos = {
            "modelo_embedding": nombre_modelo,
            "fragmentos_indice": coleccion.count(),
            "preguntas": len(preguntas),
            "segunda_corrida_identica": repetible,
            "resultados": resultados,
        }
        texto = json.dumps(datos, ensure_ascii=False, indent=2)
        if args.salida:
            args.salida.write_text(texto + "\n", encoding="utf-8")
            print(f"Resultados guardados en {args.salida}")
        else:
            print(texto)
    except (ErrorIndice, ValueError) as error:
        parser.exit(1, f"{error}\n")
    except Exception as error:
        parser.exit(1, f"No se pudo evaluar la recuperación ({type(error).__name__}).\n")


if __name__ == "__main__":
    main()
