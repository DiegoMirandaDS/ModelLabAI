"""Capa HTTP FastAPI de ModelLab AI (sin lógica de negocio)."""

from __future__ import annotations

from typing import Annotated

from fastapi import FastAPI, File, Form, HTTPException, Path, UploadFile

from servicio import config, logica
from servicio.errores import registrar
from servicio.esquemas import (
    Consulta,
    ErrorRespuesta,
    EstadoSalud,
    FichaDataset,
    PerfilDataset,
    RespuestaConsulta,
    RespuestaEjecucionETL,
    RespuestaPrevisualizacionETL,
    RespuestaRecomendacion,
    SolicitudRecomendacion,
)

app = FastAPI(
    title="ModelLab AI",
    version="0.3.0",
    description=(
        "Servicio HTTP para perfilado determinista de CSV, recomendación de ETL "
        "y estrategia de modelado respaldada por el corpus técnico de ModelLab AI."
    ),
)
registrar(app)

ENTRADA_INVALIDA = {"model": ErrorRespuesta, "description": "Entrada inválida (422)."}
NO_ENCONTRADO = {"model": ErrorRespuesta, "description": "Recurso no encontrado (404)."}
ERROR_INTERNO = {"model": ErrorRespuesta, "description": "Error interno genérico (500)."}
NO_DISPONIBLE = {"model": ErrorRespuesta, "description": "Modelo real sin clave configurada (503)."}


@app.get(
    "/salud",
    response_model=EstadoSalud,
    tags=["sistema"],
    summary="Comprobar el estado operativo del servicio",
)
def salud() -> EstadoSalud:
    return EstadoSalud(
        estado="ok",
        entorno=config.entorno(),
        modelo=config.modo_modelo(),
        clave_modelo="configurado" if config.modelo_configurado() else "sin clave",
        datasets_disponibles=logica.listar_datasets(),
    )


@app.get(
    "/datasets/{dataset_id}",
    response_model=FichaDataset,
    tags=["datasets"],
    summary="Consultar metadatos de un dataset público del catálogo",
    responses={404: NO_ENCONTRADO, 422: ENTRADA_INVALIDA, 500: ERROR_INTERNO},
)
def consultar_dataset(
    dataset_id: Annotated[
        str,
        Path(
            pattern=r"^[a-z][a-z0-9_]{1,40}$",
            description="Identificador en minúsculas con letras, dígitos o guion bajo.",
            examples=["iranian_churn"],
        ),
    ],
) -> FichaDataset:
    ficha = logica.obtener_dataset(dataset_id)
    if ficha is None:
        raise HTTPException(status_code=404, detail=f"No existe el dataset '{dataset_id}'.")
    return FichaDataset(**ficha)


@app.post(
    "/datasets/perfilar",
    response_model=PerfilDataset,
    tags=["datasets"],
    summary="Perfilar un archivo CSV cargado o un dataset del catálogo",
    responses={404: NO_ENCONTRADO, 422: ENTRADA_INVALIDA, 500: ERROR_INTERNO},
)
async def perfilar_dataset(
    archivo: Annotated[
        UploadFile | None,
        File(description="Archivo CSV tabular cargado por el usuario (opcional si se indica dataset_id)."),
    ] = None,
    dataset_id: Annotated[
        str | None,
        Form(description="Identificador de dataset del catálogo (por ejemplo, iranian_churn)."),
    ] = None,
    objetivo: Annotated[
        str | None,
        Form(description="Nombre de la columna objetivo; si se omite, se sugiere automáticamente."),
    ] = None,
) -> PerfilDataset:
    contenido = await archivo.read() if archivo is not None else None
    nombre = archivo.filename if archivo is not None else None
    try:
        perfil = logica.perfilar_dataset(
            contenido_csv=contenido,
            nombre_archivo=nombre,
            dataset_id=dataset_id,
            objetivo=objetivo,
        )
    except KeyError:
        raise HTTPException(status_code=404, detail=f"No existe el dataset '{dataset_id}'.")
    return PerfilDataset(**perfil)


@app.post(
    "/recomendar",
    response_model=RespuestaRecomendacion,
    tags=["recomendacion"],
    summary="Generar diagnóstico, plan de ETL y estrategia de modelado con citas",
    responses={404: NO_ENCONTRADO, 422: ENTRADA_INVALIDA, 500: ERROR_INTERNO, 503: NO_DISPONIBLE},
)
def recomendar(solicitud: SolicitudRecomendacion) -> RespuestaRecomendacion:
    try:
        resultado = logica.recomendar_plan(
            dataset_id=solicitud.dataset_id,
            objetivo=solicitud.objetivo,
            perfil=solicitud.perfil,
            mensaje=solicitud.mensaje,
            preferencias=solicitud.preferencias.model_dump() if solicitud.preferencias else None,
        )
    except KeyError:
        raise HTTPException(
            status_code=404,
            detail=f"No existe el dataset '{solicitud.dataset_id}'.",
        )
    return RespuestaRecomendacion(**resultado)


@app.post(
    "/etl/previsualizar",
    response_model=RespuestaPrevisualizacionETL,
    tags=["etl"],
    summary="Previsualizar transformaciones ETL sin modificar el archivo original (RF-04)",
    responses={404: NO_ENCONTRADO, 422: ENTRADA_INVALIDA, 500: ERROR_INTERNO},
)
async def previsualizar_etl(
    plan_json: Annotated[
        str,
        Form(description="JSON con objetivo, operaciones por columna y opciones globales del ETL."),
    ],
    archivo: Annotated[
        UploadFile | None,
        File(description="Archivo CSV original (opcional si se indica dataset_id)."),
    ] = None,
    dataset_id: Annotated[
        str | None,
        Form(description="Identificador de dataset del catálogo (por ejemplo, iranian_churn)."),
    ] = None,
) -> RespuestaPrevisualizacionETL:
    contenido = await archivo.read() if archivo is not None else None
    nombre = archivo.filename if archivo is not None else None
    try:
        resultado = logica.previsualizar_etl(
            plan_json=plan_json,
            contenido_csv=contenido,
            nombre_archivo=nombre,
            dataset_id=dataset_id,
        )
    except KeyError:
        raise HTTPException(status_code=404, detail=f"No existe el dataset '{dataset_id}'.")
    return RespuestaPrevisualizacionETL(**resultado)


@app.post(
    "/etl/ejecutar",
    response_model=RespuestaEjecucionETL,
    tags=["etl"],
    summary="Ejecutar plan ETL tras aprobación explícita y generar CSV limpio + script Python (RF-04)",
    responses={404: NO_ENCONTRADO, 422: ENTRADA_INVALIDA, 500: ERROR_INTERNO},
)
async def ejecutar_etl(
    plan_json: Annotated[
        str,
        Form(
            description=(
                "JSON con objetivo, operaciones, opciones globales y aprobacion_explicita=true."
            )
        ),
    ],
    archivo: Annotated[
        UploadFile | None,
        File(description="Archivo CSV original (opcional si se indica dataset_id)."),
    ] = None,
    dataset_id: Annotated[
        str | None,
        Form(description="Identificador de dataset del catálogo (por ejemplo, iranian_churn)."),
    ] = None,
) -> RespuestaEjecucionETL:
    contenido = await archivo.read() if archivo is not None else None
    nombre = archivo.filename if archivo is not None else None
    try:
        resultado = logica.ejecutar_etl(
            plan_json=plan_json,
            contenido_csv=contenido,
            nombre_archivo=nombre,
            dataset_id=dataset_id,
        )
    except KeyError:
        raise HTTPException(status_code=404, detail=f"No existe el dataset '{dataset_id}'.")
    return RespuestaEjecucionETL(**resultado)


@app.post(
    "/consultas",
    response_model=RespuestaConsulta,
    tags=["consultas"],
    summary="Consultar el corpus técnico de ModelLab AI con citas",
    responses={422: ENTRADA_INVALIDA, 500: ERROR_INTERNO, 503: NO_DISPONIBLE},
)
def consultar(consulta: Consulta) -> RespuestaConsulta:
    resultado = logica.responder_consulta(consulta.pregunta)
    return RespuestaConsulta(**resultado)
