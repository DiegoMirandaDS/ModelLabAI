"""Verifica la documentacion OpenAPI y los criterios CA-01 a CA-06 de servicio/."""

from __future__ import annotations

import os
from fastapi.testclient import TestClient

from servicio.main import app

cliente = TestClient(app, raise_server_exceptions=False)

ESQUEMAS_EXIGIDOS = (
    "Consulta",
    "RespuestaConsulta",
    "SolicitudRecomendacion",
    "RespuestaRecomendacion",
    "PerfilDataset",
    "FichaDataset",
    "EstadoSalud",
    "ErrorRespuesta",
)

CSV_GENERICO = (
    "id_cliente,edad,ciudad,monto,abandono\n"
    "C001,25,Santiago,100.5,0\n"
    "C002,,Valparaiso,220.0,1\n"
    "C003,41,Santiago,150.0,0\n"
    "C004,33,Concepcion,310.0,1\n"
).encode("utf-8")


def _esquema() -> dict:
    return cliente.get("/openapi.json").json()


def docs_navegables() -> tuple[bool, str]:
    r = cliente.get("/docs")
    if r.status_code != 200:
        return False, f"/docs responde {r.status_code}"
    rutas = sorted(_esquema()["paths"])
    esperadas = {
        "/consultas",
        "/datasets/perfilar",
        "/datasets/{dataset_id}",
        "/recomendar",
        "/salud",
    }
    ok = esperadas.issubset(set(rutas))
    return ok, f"rutas documentadas: {rutas}"


def campos_documentados() -> tuple[bool, str]:
    esquemas = _esquema()["components"]["schemas"]
    sin = [
        f"{nombre}.{campo}"
        for nombre in ESQUEMAS_EXIGIDOS
        for campo, datos in esquemas[nombre]["properties"].items()
        if "description" not in datos
    ]
    if sin:
        return False, f"sin descripcion: {sin}"
    return True, f"todos los campos de {len(ESQUEMAS_EXIGIDOS)} esquemas tienen descripcion"


def ca_01() -> tuple[bool, str]:
    r_cat = cliente.post("/datasets/perfilar", data={"dataset_id": "iranian_churn"})
    r_csv = cliente.post(
        "/datasets/perfilar",
        files={"archivo": ("clientes_prueba.csv", CSV_GENERICO, "text/csv")},
        data={"objetivo": "abandono"},
    )
    requeridos = {"filas", "columnas", "duplicados_exactos", "objetivo"}
    ok = (
        r_cat.status_code == 200
        and requeridos.issubset(r_cat.json())
        and r_csv.status_code == 200
        and r_csv.json()["filas"] == 4
        and r_csv.json()["objetivo"]["columna"] == "abandono"
    )
    return ok, f"catalogo={r_cat.status_code} ({r_cat.json().get('filas')} filas), csv={r_csv.status_code} ({r_csv.json().get('filas')} filas)"


def ca_02() -> tuple[bool, str]:
    r_vacio = cliente.post(
        "/datasets/perfilar",
        files={"archivo": ("vacio.csv", b"", "text/csv")},
    )
    r_ext = cliente.post(
        "/datasets/perfilar",
        files={"archivo": ("datos.txt", b"a,b\n1,2\n3,4\n", "text/plain")},
    )
    r_obj = cliente.post(
        "/datasets/perfilar",
        data={"dataset_id": "iranian_churn", "objetivo": "ColumnaInexistente"},
    )
    ok = all(
        r.status_code == 422
        and {"codigo", "mensaje", "campos"}.issubset(r.json())
        for r in (r_vacio, r_ext, r_obj)
    )
    return ok, f"estados: vacio={r_vacio.status_code}, ext={r_ext.status_code}, objetivo={r_obj.status_code}"


def ca_03() -> tuple[bool, str]:
    r = cliente.post(
        "/recomendar",
        json={"dataset_id": "iranian_churn", "objetivo": "Churn"},
    )
    datos = r.json()
    ok = (
        r.status_code == 200
        and bool(datos.get("plan_etl"))
        and bool(datos.get("estrategia_modelado"))
        and len(datos.get("fuentes", [])) >= 1
        and bool(datos.get("trace_id"))
    )
    return ok, f"estado={r.status_code}, columnas_etl={len(datos.get('plan_etl', []))}, fuentes={datos.get('fuentes', [])}"


def ca_04() -> tuple[bool, str]:
    r = cliente.post(
        "/consultas",
        json={"pregunta": "¿Por qué se conserva el valor 10 de Charge Amount?"},
    )
    datos = r.json()
    ok = (
        r.status_code == 200
        and any("iranian-churn.md" in f for f in datos.get("fuentes", []))
        and bool(datos.get("trace_id"))
    )
    return ok, f"estado={r.status_code}, fuentes={datos.get('fuentes', [])}"


def ca_05() -> tuple[bool, str]:
    r = cliente.post(
        "/consultas",
        json={"pregunta": "¿Cuál es el teléfono de soporte de la empresa?"},
    )
    datos = r.json()
    ok = (
        r.status_code == 200
        and datos.get("fuentes") == []
        and "no encuentro" in datos.get("respuesta", "").lower()
    )
    return ok, f"estado={r.status_code}, fuentes={datos.get('fuentes')}"


def ca_06() -> tuple[bool, str]:
    anterior_modelo = os.environ.get("MODELO")
    anterior_clave = os.environ.get("GEMINI_API_KEY")
    try:
        os.environ["MODELO"] = "real"
        os.environ["GEMINI_API_KEY"] = ""
        r = cliente.post(
            "/consultas",
            json={"pregunta": "¿Cómo se imputan valores nulos numéricos?"},
        )
        datos = r.json()
        ok = r.status_code == 503 and datos.get("codigo") == "servicio_no_disponible"
        return ok, f"estado={r.status_code}, codigo={datos.get('codigo')}"
    finally:
        if anterior_modelo is None:
            os.environ.pop("MODELO", None)
        else:
            os.environ["MODELO"] = anterior_modelo
        if anterior_clave is None:
            os.environ.pop("GEMINI_API_KEY", None)
        else:
            os.environ["GEMINI_API_KEY"] = anterior_clave


COMPROBACIONES = [
    ("DOC-1", "documentacion navegable en /docs", docs_navegables),
    ("DOC-2", "campos documentados en esquemas OpenAPI", campos_documentados),
    ("CA-01", "perfilado determinista de iranian_churn y CSV generico", ca_01),
    ("CA-02", "rechazo 422 ante CSV vacio, extension invalida u objetivo inexistente", ca_02),
    ("CA-03", "recomendacion ETL y estrategia con citas y trace_id", ca_03),
    ("CA-04", "consulta RAG con cita de iranian-churn.md", ca_04),
    ("CA-05", "abstencion honesta y fuentes vacias fuera de corpus", ca_05),
    ("CA-06", "respuesta 503 explicita en MODELO=real sin clave", ca_06),
]


def ejecutar(comprobaciones: list) -> bool:
    cumplidas = 0
    for id_, descripcion, prueba in comprobaciones:
        try:
            ok, evidencia = prueba()
        except Exception as error:  # noqa: BLE001
            ok = False
            evidencia = f"error: {type(error).__name__}({error})"
        estado = "PASA " if ok else "FALLA"
        print(f"{estado} {id_} {descripcion} -> {evidencia}")
        cumplidas += 1 if ok else 0
    print(f"\n{cumplidas} de {len(comprobaciones)} comprobaciones cumplidas")
    return cumplidas == len(comprobaciones)


if __name__ == "__main__":
    raise SystemExit(0 if ejecutar(COMPROBACIONES) else 1)
