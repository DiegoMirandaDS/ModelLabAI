"""Manejo uniforme de errores HTTP para el servicio FastAPI de ModelLab AI."""

from __future__ import annotations

import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from src.perfilador_generico import ErrorCSV

logger = logging.getLogger("servicio")

CODIGOS = {
    400: "solicitud_invalida",
    404: "no_encontrado",
    405: "metodo_no_permitido",
    422: "entrada_invalida",
    503: "servicio_no_disponible",
}


class ErrorValidacionNegocio(Exception):
    """Error 422 emitido por validaciones de negocio fuera del esquema Pydantic."""

    def __init__(self, campo: str, problema: str) -> None:
        super().__init__(problema)
        self.campo = campo
        self.problema = problema


class ServicioNoDisponibleError(Exception):
    """Error 503 explícito cuando MODELO=real carece de GEMINI_API_KEY."""

    def __init__(self, mensaje: str) -> None:
        super().__init__(mensaje)
        self.mensaje = mensaje


def respuesta_error(estado: int, codigo: str, mensaje: str, **extra) -> JSONResponse:
    contenido = {"codigo": codigo, "mensaje": mensaje, **extra}
    return JSONResponse(status_code=estado, content=contenido)


async def entrada_invalida(request: Request, exc: RequestValidationError) -> JSONResponse:
    campos = []
    for err in exc.errors():
        partes = [p for p in err["loc"][1:] if isinstance(p, str)]
        campos.append(
            {
                "campo": ".".join(partes) or "cuerpo",
                "problema": err["msg"],
            }
        )
    return respuesta_error(
        422,
        "entrada_invalida",
        "La petición no cumple el formato esperado.",
        campos=campos,
    )


async def error_csv(request: Request, exc: ErrorCSV) -> JSONResponse:
    return respuesta_error(
        422,
        "entrada_invalida",
        "El archivo CSV o la columna objetivo no cumplen los requisitos.",
        campos=[{"campo": exc.campo, "problema": exc.mensaje}],
    )


async def error_negocio_422(request: Request, exc: ErrorValidacionNegocio) -> JSONResponse:
    return respuesta_error(
        422,
        "entrada_invalida",
        "La petición no cumple los requisitos de entrada.",
        campos=[{"campo": exc.campo, "problema": exc.problema}],
    )


async def error_no_disponible(request: Request, exc: ServicioNoDisponibleError) -> JSONResponse:
    return respuesta_error(503, "servicio_no_disponible", exc.mensaje)


async def error_http(request: Request, exc: StarletteHTTPException) -> JSONResponse:
    codigo = CODIGOS.get(exc.status_code, f"http_{exc.status_code}")
    return respuesta_error(exc.status_code, codigo, str(exc.detail))


async def error_interno(request: Request, exc: Exception) -> JSONResponse:
    logger.error(
        "error interno en %s %s: %s",
        request.method,
        request.url.path,
        type(exc).__name__,
    )
    return respuesta_error(500, "error_interno", "Ocurrió un error inesperado.")


def registrar(app: FastAPI) -> None:
    app.add_exception_handler(RequestValidationError, entrada_invalida)
    app.add_exception_handler(ErrorCSV, error_csv)
    app.add_exception_handler(ErrorValidacionNegocio, error_negocio_422)
    app.add_exception_handler(ServicioNoDisponibleError, error_no_disponible)
    app.add_exception_handler(StarletteHTTPException, error_http)
    app.add_exception_handler(Exception, error_interno)
