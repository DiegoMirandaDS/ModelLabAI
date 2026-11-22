"""Indexa el corpus técnico de ModelLab AI en una colección persistente de Chroma."""

import argparse
from dataclasses import dataclass
from hashlib import sha256
import json
import os
from pathlib import Path
import re

import chromadb
from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.datos import RAIZ

CORPUS = RAIZ / "docs" / "rag"
INDICE = RAIZ / "vectorstore"
COLECCION = "modellab-tecnico"
MODELO_EMBEDDING = "gemini-embedding-001"
ESQUEMA = 1
ENCABEZADO = re.compile(r"^## (.+?) \{#([a-z0-9-]+)\}\s*$", re.MULTILINE)


class ErrorIndice(ValueError):
    """Error de configuración que se puede mostrar en la CLI."""


@dataclass(frozen=True)
class Fragmento:
    id: str
    texto: str
    fuente: str
    seccion: str

    def metadata(self):
        return {
            "fuente": self.fuente,
            "seccion": self.seccion,
            "sha256": sha256(self.texto.encode("utf-8")).hexdigest(),
        }


def cargar_corpus(carpeta):
    splitter = RecursiveCharacterTextSplitter(chunk_size=1600, chunk_overlap=150)
    fragmentos = []
    for ruta in sorted(carpeta.glob("*.md")):
        texto = ruta.read_text(encoding="utf-8").strip()
        titulo = texto.splitlines()[0].removeprefix("# ").strip() if texto else ""
        partes = ENCABEZADO.split(texto)
        if not titulo or not texto.startswith("# ") or partes[0].strip() != f"# {titulo}" or len(partes) < 4:
            raise ErrorIndice(f"Documento sin título o secciones indexables: {ruta.name}")
        for seccion, ancla, cuerpo in zip(partes[1::3], partes[2::3], partes[3::3]):
            if not cuerpo.strip():
                raise ErrorIndice(f"Sección vacía: {ruta.name}#{ancla}")
            for numero, parte in enumerate(splitter.split_text(cuerpo.strip()), start=1):
                identificador = f"{ruta.stem}#{ancla}:{numero}"
                fragmentos.append(Fragmento(identificador, f"{titulo} — {seccion}\n\n{parte}", ruta.name, seccion))
    if not fragmentos:
        raise ErrorIndice("El corpus no contiene documentos Markdown indexables.")
    if len({fragmento.id for fragmento in fragmentos}) != len(fragmentos):
        raise ErrorIndice("El corpus incluye identificadores de sección duplicados.")
    if len({fragmento.texto for fragmento in fragmentos}) != len(fragmentos):
        raise ErrorIndice("El corpus incluye fragmentos idénticos.")
    return fragmentos


def abrir_coleccion(ruta, modelo, crear=False):
    if not crear and not (ruta / "chroma.sqlite3").is_file():
        raise ErrorIndice("No hay índice persistido. Ejecuta la indexación primero.")
    cliente = chromadb.PersistentClient(path=str(ruta))
    metadata = {"modelo_embedding": modelo, "esquema": ESQUEMA}
    if crear:
        coleccion = cliente.get_or_create_collection(
            COLECCION, embedding_function=None, metadata=metadata,
            configuration={"hnsw": {"space": "cosine"}},
        )
    else:
        coleccion = cliente.get_collection(COLECCION, embedding_function=None)
    if coleccion.metadata != metadata:
        raise ErrorIndice("El índice usa otro modelo de embeddings o formato. Elige otro directorio.")
    return coleccion


def indexar(fragmentos, coleccion, embeddings):
    estado = coleccion.get(include=["metadatas"])
    existentes = dict(zip(estado["ids"], estado["metadatas"]))
    actuales = {fragmento.id: fragmento.metadata() for fragmento in fragmentos}
    cambios = [fragmento for fragmento in fragmentos if existentes.get(fragmento.id) != actuales[fragmento.id]]
    obsoletos = sorted(existentes.keys() - actuales.keys())

    if cambios:
        textos = [fragmento.texto for fragmento in cambios]
        coleccion.upsert(
            ids=[fragmento.id for fragmento in cambios],
            documents=textos,
            metadatas=[actuales[fragmento.id] for fragmento in cambios],
            embeddings=embeddings.embed_documents(textos),
        )
    if obsoletos:
        coleccion.delete(ids=obsoletos)

    return {
        "fragmentos": coleccion.count(),
        "agregados": sum(fragmento.id not in existentes for fragmento in cambios),
        "actualizados": sum(fragmento.id in existentes for fragmento in cambios),
        "retirados": len(obsoletos),
    }


def modelo_configurado():
    load_dotenv()
    return os.getenv("GEMINI_EMBEDDING_MODEL", MODELO_EMBEDDING).removeprefix("models/")


def crear_embeddings(modelo):
    return GoogleGenerativeAIEmbeddings(
        model=f"models/{modelo}", google_api_key=os.environ["GEMINI_API_KEY"]
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("accion", choices=["indexar", "contar"])
    parser.add_argument("--corpus", type=Path, default=CORPUS)
    parser.add_argument("--indice", type=Path, default=INDICE)
    args = parser.parse_args()
    try:
        modelo = modelo_configurado()
        if args.accion == "indexar":
            fragmentos = cargar_corpus(args.corpus)
            coleccion = abrir_coleccion(args.indice, modelo, crear=True)
            salida = indexar(fragmentos, coleccion, crear_embeddings(modelo))
        else:
            salida = {"fragmentos": abrir_coleccion(args.indice, modelo).count()}
    except ErrorIndice as error:
        parser.exit(1, f"{error}\n")
    except Exception as error:
        parser.exit(1, f"No se pudo completar la operación del índice ({type(error).__name__}).\n")
    print(json.dumps(salida, ensure_ascii=False))


if __name__ == "__main__":
    main()
