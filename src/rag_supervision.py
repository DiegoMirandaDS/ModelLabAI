"""Propone y resuelve cambios del prompt del RAG con supervisión humana."""

import argparse
from contextlib import closing, contextmanager
from datetime import datetime, timezone
from difflib import unified_diff
import json
from pathlib import Path
import sqlite3
from typing import TypedDict
from uuid import uuid4

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

from src.rag_prompts import ARCHIVO_GOBERNANZA, V1, VERSIONES, leer_registro, verificar_version


class Estado(TypedDict, total=False):
    id_propuesta: str
    propuesta: dict
    revision_base: int
    resultado: dict


def preparar_registro(conexion):
    with conexion:
        conexion.execute("""
            CREATE TABLE IF NOT EXISTS prompt_activo (
                id INTEGER PRIMARY KEY CHECK(id = 1),
                version TEXT NOT NULL, huella TEXT NOT NULL, revision INTEGER NOT NULL
            )
        """)
        conexion.execute("""
            CREATE TABLE IF NOT EXISTS decisiones_prompt (
                id_propuesta TEXT PRIMARY KEY, resultado TEXT NOT NULL
            )
        """)
        conexion.execute(
            "INSERT OR IGNORE INTO prompt_activo VALUES (1, ?, ?, 0)", (V1.nombre, V1.huella)
        )


def registrar_decision(conexion, estado, decision):
    propuesta = estado["propuesta"]
    version = verificar_version(propuesta["version"], propuesta["huella"])
    with conexion:
        conexion.execute("BEGIN IMMEDIATE")
        fila = conexion.execute(
            "SELECT resultado FROM decisiones_prompt WHERE id_propuesta = ?", (estado["id_propuesta"],)
        ).fetchone()
        if fila:
            return json.loads(fila[0])
        activa, revision = leer_registro(conexion)
        estado_decision = "rechazada"
        if decision and revision != estado["revision_base"]:
            estado_decision = "obsoleta"
        elif decision:
            conexion.execute(
                "UPDATE prompt_activo SET version = ?, huella = ?, revision = revision + 1 WHERE id = 1",
                (version.nombre, version.huella),
            )
            activa = version
            estado_decision = "activada"
        resultado = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "id_propuesta": estado["id_propuesta"],
            "estado": estado_decision,
            "aprobado": estado_decision == "activada",
            "version_propuesta": version.nombre,
            "huella_propuesta": version.huella,
            "version_activa": activa.nombre,
            "huella_activa": activa.huella,
        }
        conexion.execute(
            "INSERT INTO decisiones_prompt VALUES (?, ?)",
            (estado["id_propuesta"], json.dumps(resultado, ensure_ascii=False)),
        )
    return resultado


@contextmanager
def abrir_supervision(ruta):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with (
        closing(sqlite3.connect(ruta, check_same_thread=False)) as conexion,
        SqliteSaver.from_conn_string(str(ruta)) as checkpoint,
    ):
        preparar_registro(conexion)

        def revisar(estado):
            decision = interrupt(estado["propuesta"])
            if type(decision) is not bool:
                raise ValueError("La revisión requiere una aprobación o un rechazo explícito.")
            return {"resultado": registrar_decision(conexion, estado, decision)}

        flujo = StateGraph(Estado)
        flujo.add_node("revision_humana", revisar)
        flujo.add_edge(START, "revision_humana")
        flujo.add_edge("revision_humana", END)
        yield flujo.compile(checkpointer=checkpoint), conexion


def texto_diff(anterior, propuesta):
    return "\n".join(unified_diff(
        anterior.texto.splitlines(), propuesta.texto.splitlines(),
        fromfile=anterior.nombre, tofile=propuesta.nombre, lineterm="",
    ))


def config(id_propuesta):
    return {"configurable": {"thread_id": id_propuesta}}


def proponer(grafo, conexion, version):
    actual, revision = leer_registro(conexion)
    if version.huella == actual.huella:
        raise ValueError("Esa versión ya está activa.")
    identificador = uuid4().hex
    propuesta = {
        **version.resumen(),
        "motivo": "Se requiere revisión humana antes de activar una versión para las consultas del RAG.",
        "base": actual.resumen(),
        "diff": texto_diff(actual, version),
    }
    return grafo.invoke({
        "id_propuesta": identificador, "propuesta": propuesta, "revision_base": revision,
    }, config(identificador))


def resolver(grafo, identificador, aprobado):
    contexto = config(identificador)
    estado = grafo.get_state(contexto)
    previo = estado.values.get("resultado")
    if previo:
        return previo
    if not any(tarea.interrupts for tarea in estado.tasks):
        raise ValueError("No hay una propuesta pendiente con ese identificador.")
    return grafo.invoke(Command(resume=aprobado), contexto)["resultado"]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archivo", type=Path, default=ARCHIVO_GOBERNANZA)
    acciones = parser.add_subparsers(dest="accion", required=True)
    acciones.add_parser("estado", help="Muestra el prompt activo y las versiones registradas")
    acciones.add_parser("historial", help="Muestra decisiones ya registradas")
    propuesta = acciones.add_parser("proponer", help="Abre una revisión pendiente de activación")
    propuesta.add_argument("version", choices=VERSIONES)
    decision = acciones.add_parser("resolver", help="Aprueba o rechaza una revisión pendiente")
    decision.add_argument("id_propuesta")
    decision.add_argument("decision", choices=["aprobar", "rechazar"])
    args = parser.parse_args(argv)
    try:
        with abrir_supervision(args.archivo) as (grafo, conexion):
            if args.accion == "proponer":
                estado = proponer(grafo, conexion, VERSIONES[args.version])
                salida = {
                    "id_propuesta": estado["id_propuesta"],
                    "estado": "pendiente",
                    "revision": estado["__interrupt__"][0].value,
                }
            elif args.accion == "resolver":
                salida = resolver(grafo, args.id_propuesta, args.decision == "aprobar")
            elif args.accion == "historial":
                filas = conexion.execute("SELECT resultado FROM decisiones_prompt ORDER BY rowid")
                salida = [json.loads(resultado) for (resultado,) in filas]
            else:
                activa, revision = leer_registro(conexion)
                salida = {"activa": activa.resumen(), "revision": revision,
                          "versiones": [version.resumen() for version in VERSIONES.values()]}
    except (ValueError, sqlite3.Error) as error:
        parser.exit(1, f"Supervisión: {error}\n")
    print(json.dumps(salida, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
