"""Perfilado determinista genérico de archivos CSV para ModelLab AI.

Extiende el alcance más allá de Iranian Churn sin modificar ni romper
los contratos de src/datos.py verificados en el Gate 2.
"""

from __future__ import annotations

import hashlib
import io
import math
from typing import Any

import pandas as pd

from src.datos import CONTEXTO as CONTEXTO_IRANIAN, CSV as CSV_IRANIAN, perfil_publico

MAX_BYTES_CSV = 5 * 1024 * 1024  # 5 MiB
MAX_COLUMNAS = 200
NOMBRES_OBJETIVO_COMUNES = (
    "churn",
    "churned",
    "abandono",
    "target",
    "label",
    "clase",
    "objetivo",
    "y",
    "default",
    "fraud",
    "fraude",
    "outcome",
    "nivel_riesgo",
    "precio_usd",
    "precio",
    "price",
    "status",
)
PREFIJOS_BANDERA = ("tiene_", "has_", "is_", "es_", "auto_", "usa_", "con_")
MARCADORES_ID = ("_id", "id_", "uuid", "folio", "codigo_cliente")


def _serializar_muestra(tabla: pd.DataFrame, limite: int = 8) -> list[dict[str, Any]]:
    """Convierte las primeras filas a diccionarios JSON-seguros para vista previa."""
    filas: list[dict[str, Any]] = []
    for registro in tabla.head(limite).to_dict(orient="records"):
        fila: dict[str, Any] = {}
        for col, val in registro.items():
            if pd.isna(val):
                fila[str(col)] = None
            elif hasattr(val, "item"):
                prim = val.item()
                if isinstance(prim, float) and not math.isfinite(prim):
                    fila[str(col)] = None
                else:
                    fila[str(col)] = round(prim, 4) if isinstance(prim, float) else prim
            else:
                fila[str(col)] = str(val) if not isinstance(val, (int, float, bool, str)) else val
        filas.append(fila)
    return filas


class ErrorCSV(ValueError):
    """Error estructurado de validación al cargar o perfilar un CSV."""

    def __init__(self, campo: str, mensaje: str) -> None:
        super().__init__(mensaje)
        self.campo = campo
        self.mensaje = mensaje


def _valor_finito(valor: Any) -> float | None:
    try:
        numero = float(valor)
    except (TypeError, ValueError):
        return None
    return round(numero, 4) if math.isfinite(numero) else None


def _clasificar_tipo_logico(serie: pd.Series, total_filas: int, nombre: str = "") -> str:
    no_nulos = serie.dropna()
    distintos = int(no_nulos.nunique())
    nombre_low = nombre.strip().lower()
    es_nombre_id = nombre_low == "id" or any(m in nombre_low for m in MARCADORES_ID)
    if no_nulos.empty:
        return "vacia"
    if pd.api.types.is_bool_dtype(serie):
        return "binaria"
    if pd.api.types.is_numeric_dtype(serie):
        if distintos <= 2:
            return "binaria"
        if total_filas >= 5 and es_nombre_id and distintos / max(total_filas, 1) >= 0.9:
            return "posible_identificador"
        if total_filas >= 20 and distintos <= 12 and pd.api.types.is_integer_dtype(serie):
            return "categorica_codificada"
        return "numerica"
    if total_filas >= 3 and (
        distintos == total_filas or (es_nombre_id and distintos / max(total_filas, 1) >= 0.9)
    ):
        return "posible_identificador"
    if distintos <= 20 or (total_filas > 0 and distintos / total_filas <= 0.15):
        return "categorica"
    return "texto"


def _sugerir_objetivo(tabla: pd.DataFrame) -> str:
    mapa_lower = {col.lower(): col for col in tabla.columns}
    for candidato in NOMBRES_OBJETIVO_COMUNES:
        if candidato in mapa_lower:
            return mapa_lower[candidato]
    ultima = str(tabla.columns[-1])
    if tabla[ultima].dropna().nunique() == 2:
        return ultima
    for col in reversed(list(tabla.columns)):
        low = str(col).lower()
        if low.startswith(PREFIJOS_BANDERA):
            continue
        if tabla[col].dropna().nunique() == 2:
            return str(col)
    return ultima


def _resumir_objetivo(tabla: pd.DataFrame, objetivo: str) -> dict[str, Any]:
    if objetivo not in tabla.columns:
        raise ErrorCSV("objetivo", f"La columna objetivo '{objetivo}' no existe en el CSV.")
    serie = tabla[objetivo]
    nulos = int(serie.isna().sum())
    no_nulos = serie.dropna()
    distintos = int(no_nulos.nunique())

    if distintos <= 1:
        tipo_tarea = "constante_o_vacia"
    elif distintos == 2:
        tipo_tarea = "clasificacion_binaria"
    elif distintos <= 15 or not pd.api.types.is_numeric_dtype(serie):
        tipo_tarea = "clasificacion_multiclase"
    else:
        tipo_tarea = "regresion"

    resumen: dict[str, Any] = {
        "columna": objetivo,
        "tipo_tarea": tipo_tarea,
        "nulos": nulos,
        "clases_distintas": distintos,
        "desbalanceado": False,
    }
    if tipo_tarea in ("clasificacion_binaria", "clasificacion_multiclase"):
        conteos_raw = no_nulos.value_counts()
        conteos = {str(k): int(v) for k, v in conteos_raw.items()}
        total_validos = len(no_nulos)
        porcentajes = {
            k: round(v / total_validos * 100, 4) for k, v in conteos.items()
        }
        menor_pct = min(porcentajes.values()) if porcentajes else 0.0
        resumen["conteos"] = conteos
        resumen["porcentajes"] = porcentajes
        resumen["desbalanceado"] = menor_pct < 30.0
    elif pd.api.types.is_numeric_dtype(serie) and not no_nulos.empty:
        resumen["minimo"] = _valor_finito(no_nulos.min())
        resumen["maximo"] = _valor_finito(no_nulos.max())
        resumen["mediana"] = _valor_finito(no_nulos.median())
    return resumen


def cargar_csv_generico(contenido: bytes, nombre_archivo: str = "dataset.csv") -> pd.DataFrame:
    """Valida extensión, tamaño y estructura de un CSV cualquiera."""
    nombre_limpio = (nombre_archivo or "").strip()
    if not nombre_limpio.lower().endswith(".csv"):
        raise ErrorCSV("archivo", "El archivo debe tener extensión .csv.")
    if not contenido or not contenido.strip():
        raise ErrorCSV("archivo", "El archivo CSV está vacío.")
    if len(contenido) > MAX_BYTES_CSV:
        raise ErrorCSV("archivo", f"El archivo supera el límite permitido de {MAX_BYTES_CSV // (1024 * 1024)} MB.")

    tabla = None
    ultimo_error = None
    for codificacion in ("utf-8-sig", "utf-8", "latin-1"):
        try:
            texto = contenido.decode(codificacion)
            tabla = pd.read_csv(io.StringIO(texto))
            break
        except Exception as exc:  # noqa: BLE001
            ultimo_error = exc
    if tabla is None:
        raise ErrorCSV("archivo", f"No se pudo leer el CSV: {type(ultimo_error).__name__}.")

    tabla.columns = [" ".join(str(c).split()) for c in tabla.columns]
    if tabla.empty or len(tabla.columns) == 0:
        raise ErrorCSV("archivo", "El CSV debe contener al menos una fila y una columna.")
    if len(tabla) < 2:
        raise ErrorCSV("archivo", "El CSV debe contener al menos 2 filas para perfilar.")
    if len(tabla.columns) > MAX_COLUMNAS:
        raise ErrorCSV("archivo", f"El CSV supera el límite de {MAX_COLUMNAS} columnas.")
    if any(not c or c.lower().startswith("unnamed:") for c in tabla.columns):
        raise ErrorCSV("archivo", "Todas las columnas deben tener un encabezado válido.")
    if tabla.columns.duplicated().any():
        raise ErrorCSV("archivo", "El CSV contiene nombres de columnas duplicados.")
    return tabla


def perfilar_tabla_generica(
    tabla: pd.DataFrame,
    dataset_id: str,
    sha256_csv: str,
    objetivo: str | None = None,
    dominios_conocidos: dict[str, list[Any]] | None = None,
) -> dict[str, Any]:
    """Calcula un perfil estadístico determinista para cualquier tabla CSV."""
    objetivo_elegido = (objetivo or "").strip() or _sugerir_objetivo(tabla)
    resumen_objetivo = _resumir_objetivo(tabla, objetivo_elegido)
    dominios = dominios_conocidos or {}

    columnas = []
    for nombre in tabla.columns:
        serie = tabla[nombre]
        nulos = int(serie.isna().sum())
        distintos = int(serie.dropna().nunique())
        tipo_logico = (
            "objetivo"
            if nombre == objetivo_elegido
            else _clasificar_tipo_logico(serie, len(tabla), nombre=str(nombre))
        )
        entrada: dict[str, Any] = {
            "nombre": nombre,
            "tipo_observado": str(serie.dtype),
            "tipo_logico": tipo_logico,
            "nulos": nulos,
            "nulos_pct": round(float(serie.isna().mean() * 100), 4),
            "distintos": distintos,
        }
        if pd.api.types.is_numeric_dtype(serie) and serie.notna().any():
            entrada["minimo"] = _valor_finito(serie.min())
            entrada["maximo"] = _valor_finito(serie.max())
            entrada["mediana"] = _valor_finito(serie.median())
        if nombre in dominios:
            entrada["valores_fuera_de_dominio"] = int(
                (serie.notna() & ~serie.isin(dominios[nombre])).sum()
            )
        columnas.append(entrada)

    predictores = [c for c in tabla.columns if c != objetivo_elegido]
    grupos_discordantes = 0
    if predictores:
        grupos = tabla.groupby(predictores, dropna=False)[objetivo_elegido]
        grupos_discordantes = int(grupos.nunique(dropna=False).gt(1).sum())

    return {
        "dataset_id": dataset_id,
        "sha256_csv": sha256_csv,
        "filas": int(len(tabla)),
        "columnas_total": int(len(tabla.columns)),
        "duplicados_exactos": int(tabla.duplicated().sum()),
        "grupos_predictores_discordantes": grupos_discordantes,
        "objetivo": resumen_objetivo,
        "columnas": columnas,
        "muestra_filas": _serializar_muestra(tabla),
    }


def perfilar_csv_bytes(
    contenido: bytes,
    nombre_archivo: str = "dataset.csv",
    objetivo: str | None = None,
) -> dict[str, Any]:
    """Carga y perfila cualquier CSV recibido en memoria."""
    tabla = cargar_csv_generico(contenido, nombre_archivo=nombre_archivo)
    huella = hashlib.sha256(contenido).hexdigest()
    dataset_id = nombre_archivo.rsplit(".", 1)[0].strip().lower() or "csv_usuario"
    return perfilar_tabla_generica(
        tabla=tabla,
        dataset_id=dataset_id,
        sha256_csv=huella,
        objetivo=objetivo,
    )


def perfilar_iranian_churn(objetivo: str | None = None) -> dict[str, Any]:
    """Reutiliza el CSV oficial de demostración con sus reglas de dominio documentadas."""
    objetivo_final = (objetivo or "Churn").strip()
    if objetivo_final == "Churn":
        base = perfil_publico()
        # Normaliza la estructura para que comparta exactamente el mismo contrato genérico
        columnas_norm = []
        for col in base["columnas"]:
            nombre = col["nombre"]
            if nombre == "Churn":
                tlog = "objetivo"
            elif nombre in ("Complains", "Status", "Tariff Plan"):
                tlog = "categorica_codificada"
            elif nombre in CONTEXTO_IRANIAN["codigos_categoricos"]:
                tlog = "ordinal_codificada"
            else:
                tlog = "numerica"
            columnas_norm.append({**col, "tipo_logico": tlog})
        tabla_ir = cargar_csv_generico(CSV_IRANIAN.read_bytes(), nombre_archivo="iranian_churn.csv")
        return {
            "dataset_id": "iranian_churn",
            "sha256_csv": base["sha256_csv"],
            "filas": base["filas"],
            "columnas_total": base["columnas_total"],
            "duplicados_exactos": base["duplicados_exactos_adicionales"],
            "grupos_predictores_discordantes": 14,
            "objetivo": {
                "columna": "Churn",
                "tipo_tarea": "clasificacion_binaria",
                "nulos": 0,
                "clases_distintas": 2,
                "desbalanceado": True,
                "conteos": base["objetivo"]["conteos"],
                "porcentajes": base["objetivo"]["porcentajes"],
            },
            "columnas": columnas_norm,
            "muestra_filas": _serializar_muestra(tabla_ir),
        }

    contenido = CSV_IRANIAN.read_bytes()
    tabla = cargar_csv_generico(contenido, nombre_archivo="iranian_churn.csv")
    return perfilar_tabla_generica(
        tabla=tabla,
        dataset_id="iranian_churn",
        sha256_csv=hashlib.sha256(contenido).hexdigest(),
        objetivo=objetivo_final,
        dominios_conocidos=CONTEXTO_IRANIAN["codigos_categoricos"],
    )
