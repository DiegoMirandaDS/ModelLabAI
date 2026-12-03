"""Modelos Pydantic de entrada, salida y error del servicio ModelLab AI."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class CampoError(BaseModel):
    campo: str = Field(description="Nombre del campo o zona de la petición que falló.")
    problema: str = Field(description="Descripción breve de la restricción incumplida.")


class ErrorRespuesta(BaseModel):
    codigo: str = Field(description="Código estable de error para manejo programático.")
    mensaje: str = Field(description="Mensaje legible del error sin exponer detalles internos.")
    campos: list[CampoError] | None = Field(
        default=None,
        description="Lista de campos inválidos cuando corresponde a un error 422.",
    )


class EstadoSalud(BaseModel):
    estado: Literal["ok"] = Field(description="Estado operativo del servicio HTTP.")
    entorno: str = Field(description="Nombre del entorno de ejecución (por ejemplo, desarrollo o produccion).")
    modelo: Literal["simulado", "real"] = Field(
        description="Modo activo del motor de recomendaciones y consultas."
    )
    clave_modelo: Literal["configurado", "sin clave"] = Field(
        description="Indica si GEMINI_API_KEY está presente en el entorno sin revelar su valor."
    )
    datasets_disponibles: list[str] = Field(
        description="Identificadores de datasets públicos precargados disponibles."
    )


class FichaDataset(BaseModel):
    dataset_id: str = Field(description="Identificador estable del dataset en el catálogo.")
    nombre: str = Field(description="Nombre descriptivo del conjunto de datos.")
    fuente: str = Field(description="URL o referencia de procedencia del dataset público.")
    objetivo_por_defecto: str = Field(description="Columna objetivo documentada por defecto.")
    filas: int = Field(description="Cantidad total de registros observados en el archivo.")
    columnas_total: int = Field(description="Cantidad total de columnas del archivo.")
    descripcion: str = Field(description="Resumen del alcance y contexto del dataset.")


class ColumnaPerfil(BaseModel):
    nombre: str = Field(description="Nombre normalizado de la columna en el CSV.")
    tipo_observado: str = Field(description="Tipo de dato físico inferido por pandas.")
    tipo_logico: str = Field(
        description="Clasificación lógica observada (numerica, categorica, binaria, objetivo, etc.)."
    )
    nulos: int = Field(description="Cantidad de valores nulos observados en la columna.")
    nulos_pct: float = Field(description="Porcentaje de valores nulos respecto al total de filas.")
    distintos: int = Field(description="Cantidad de valores distintos no nulos en la columna.")
    minimo: float | None = Field(default=None, description="Valor mínimo si la columna es numérica.")
    maximo: float | None = Field(default=None, description="Valor máximo si la columna es numérica.")
    mediana: float | None = Field(default=None, description="Mediana observada si la columna es numérica.")
    valores_fuera_de_dominio: int | None = Field(
        default=None,
        description="Conteo de códigos fuera del dominio documentado cuando existe diccionario.",
    )


class ResumenObjetivo(BaseModel):
    columna: str = Field(description="Nombre de la columna objetivo analizada.")
    tipo_tarea: str = Field(
        description="Tipo de problema detectado (clasificacion_binaria, clasificacion_multiclase, regresion o constante_o_vacia)."
    )
    nulos: int = Field(description="Cantidad de valores nulos en la columna objetivo.")
    clases_distintas: int = Field(description="Cantidad de valores distintos observados en el objetivo.")
    desbalanceado: bool = Field(
        description="Indica si alguna clase representa menos del 30 % de las observaciones."
    )
    conteos: dict[str, int] | None = Field(
        default=None,
        description="Conteo absoluto por clase cuando la tarea es de clasificación.",
    )
    porcentajes: dict[str, float] | None = Field(
        default=None,
        description="Porcentaje por clase cuando la tarea es de clasificación.",
    )
    minimo: float | None = Field(default=None, description="Mínimo del objetivo si es regresión.")
    maximo: float | None = Field(default=None, description="Máximo del objetivo si es regresión.")
    mediana: float | None = Field(default=None, description="Mediana del objetivo si es regresión.")


class PerfilDataset(BaseModel):
    dataset_id: str = Field(description="Identificador del dataset o nombre base del CSV cargado.")
    sha256_csv: str = Field(description="Huella SHA-256 del contenido del CSV perfilado.")
    filas: int = Field(description="Total de filas válidas observadas en el CSV.")
    columnas_total: int = Field(description="Total de columnas observadas en el CSV.")
    duplicados_exactos: int = Field(description="Cantidad de filas adicionales idénticas a otras.")
    grupos_predictores_discordantes: int = Field(
        description="Cantidad de grupos con predictores idénticos y etiquetas distintas."
    )
    objetivo: ResumenObjetivo = Field(description="Resumen y balance de la columna objetivo.")
    columnas: list[ColumnaPerfil] = Field(description="Estadísticas deterministas por columna.")


class SolicitudRecomendacion(BaseModel):
    model_config = ConfigDict(extra="forbid")

    dataset_id: str | None = Field(
        default=None,
        pattern=r"^[a-z][a-z0-9_-]{1,60}$",
        description="Identificador de un dataset del catálogo (por ejemplo, iranian_churn).",
        examples=["iranian_churn"],
    )
    objetivo: str | None = Field(
        default=None,
        min_length=1,
        max_length=80,
        description="Nombre de la columna objetivo a evaluar.",
        examples=["Churn"],
    )
    perfil: dict[str, Any] | None = Field(
        default=None,
        description="Perfil determinista ya calculado por POST /datasets/perfilar para un CSV subido.",
    )
    mensaje: str = Field(
        default="Propón un plan de ETL por columna y una estrategia de modelado.",
        min_length=3,
        max_length=500,
        description="Instrucción opcional de enfoque para la recomendación.",
        examples=["Propón ETL y estrategia de clasificación priorizando recall de abandono."],
    )

    @field_validator("mensaje")
    @classmethod
    def limpiar_mensaje(cls, valor: str) -> str:
        limpio = valor.strip()
        if len(limpio) < 3:
            raise ValueError("El mensaje debe tener al menos 3 caracteres útiles.")
        return limpio


class DecisionETL(BaseModel):
    columna: str = Field(description="Nombre exacto de la columna del dataset.")
    operacion: str = Field(description="Operación de preparación recomendada para la columna.")
    motivo: str = Field(description="Justificación basada en la evidencia estadística del perfil.")


class EstrategiaModelado(BaseModel):
    tipo_tarea: str = Field(description="Tipo de problema supervisado identificado.")
    particion: str = Field(description="Estrategia de partición y prevención de fuga recomendada.")
    modelos_candidatos: list[str] = Field(
        description="Familias de modelos recomendadas desde el baseline hasta alternativas tabulares."
    )
    metricas_primarias: list[str] = Field(
        description="Métricas prioritarias según tipo de tarea y desbalance observado."
    )
    advertencias: list[str] = Field(
        description="Limitaciones detectadas en el perfil que condicionan la evaluación."
    )


class RespuestaRecomendacion(BaseModel):
    dataset_id: str = Field(description="Identificador del dataset evaluado.")
    objetivo: str = Field(description="Columna objetivo sobre la que se construyó el plan.")
    diagnostico: list[str] = Field(
        description="Hallazgos principales de calidad y riesgo derivados del perfil."
    )
    plan_etl: list[DecisionETL] = Field(
        description="Plan de preparación recomendado columna por columna."
    )
    estrategia_modelado: EstrategiaModelado = Field(
        description="Estrategia sugerida de partición, modelos candidatos y métricas."
    )
    fuentes: list[str] = Field(
        description="Secciones del corpus técnico docs/rag/ que respaldan la recomendación."
    )
    modelo_usado: str = Field(description="Motor utilizado para producir la recomendación (simulado o Gemini).")
    trace_id: str = Field(description="Identificador único de trazabilidad de la petición.")


class Consulta(BaseModel):
    model_config = ConfigDict(extra="forbid")

    pregunta: str = Field(
        min_length=3,
        max_length=500,
        description="Pregunta técnica en lenguaje natural sobre preparación de datos, ETL o modelado.",
        examples=["¿Por qué se conserva el valor 10 de Charge Amount?"],
    )

    @field_validator("pregunta")
    @classmethod
    def limpiar_pregunta(cls, valor: str) -> str:
        limpio = valor.strip()
        if len(limpio) < 3:
            raise ValueError("La pregunta debe tener al menos 3 caracteres útiles.")
        return limpio


class RespuestaConsulta(BaseModel):
    respuesta: str = Field(description="Respuesta fundamentada en el corpus técnico o abstención explícita.")
    fuentes: list[str] = Field(
        description="Lista de fuentes citadas con archivo y sección; vacía si el corpus no cubre la consulta."
    )
    trace_id: str = Field(description="Identificador único de trazabilidad registrado sin PII.")
    modelo_usado: str = Field(description="Motor utilizado (simulado o identificador de Gemini).")
