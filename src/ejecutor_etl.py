"""Ejecutor determinista de planes ETL sobre DataFrames tabulares (RF-04).

Previsualiza y aplica transformaciones columna por columna en memoria sin
modificar nunca el archivo original, generando además un script Python
reproducible cuando el usuario aprueba explícitamente la ejecución.
"""

from __future__ import annotations

import hashlib
import math
import re
from typing import Any

import pandas as pd

from src.perfilador_generico import ErrorCSV, _serializar_muestra

OPERACIONES_PERMITIDAS = (
    "conservar",
    "revisar",
    "revisar_identificador",
    "eliminar",
    "imputar_mediana",
    "imputar_media",
    "imputar_moda",
    "codificar_indicadores",
    "codificar_frecuencia",
    "escalar_estandar",
)


def _slug_columna(valor: Any) -> str:
    limpio = re.sub(r"[^a-zA-Z0-9_]+", "_", str(valor).strip()).strip("_")
    return limpio or "vacio"


def _generar_script_python(
    dataset_id: str,
    objetivo: str,
    operaciones: list[dict[str, str]],
    eliminar_duplicados_exactos: bool,
    eliminar_objetivo_nulo: bool,
) -> str:
    """Construye un script Python reproducible y autocontenido para el plan aprobado."""
    lineas = [
        '"""Pipeline ETL reproducible generado por ModelLab AI."""',
        "",
        "from __future__ import annotations",
        "",
        "import sys",
        "from pathlib import Path",
        "",
        "import pandas as pd",
        "",
        "",
        "def ejecutar_etl(ruta_entrada: Path, ruta_salida: Path) -> pd.DataFrame:",
        "    df = pd.read_csv(ruta_entrada)",
        '    df.columns = [" ".join(str(c).split()) for c in df.columns]',
        "",
    ]

    if eliminar_objetivo_nulo:
        lineas.append(f"    # Excluir filas sin etiqueta objetivo ({objetivo})")
        lineas.append(f"    df = df.dropna(subset=[{objetivo!r}]).copy()")
        lineas.append("")

    if eliminar_duplicados_exactos:
        lineas.append("    # Eliminar duplicados exactos (aprobado por el usuario)")
        lineas.append("    df = df.drop_duplicates().copy()")
        lineas.append("")

    for paso in operaciones:
        col = paso["columna"]
        op = paso["operacion"]
        if col == objetivo or op in ("conservar", "revisar", "revisar_identificador"):
            continue
        if op == "eliminar":
            lineas.append(f"    if {col!r} in df.columns:")
            lineas.append(f"        df = df.drop(columns=[{col!r}])")
        elif op == "imputar_mediana":
            lineas.append(f"    if {col!r} in df.columns:")
            lineas.append(f"        df[{col!r}] = pd.to_numeric(df[{col!r}], errors='coerce')")
            lineas.append(f"        med = df[{col!r}].median()")
            lineas.append(f"        df[{col!r}] = df[{col!r}].fillna(0.0 if pd.isna(med) else med)")
        elif op == "imputar_media":
            lineas.append(f"    if {col!r} in df.columns:")
            lineas.append(f"        df[{col!r}] = pd.to_numeric(df[{col!r}], errors='coerce')")
            lineas.append(f"        media = df[{col!r}].mean()")
            lineas.append(f"        df[{col!r}] = df[{col!r}].fillna(0.0 if pd.isna(media) else round(float(media), 4))")
        elif op == "imputar_moda":
            lineas.append(f"    if {col!r} in df.columns:")
            lineas.append(f"        modas = df[{col!r}].dropna().mode()")
            lineas.append(f"        relleno = modas.iloc[0] if not modas.empty else 'desconocido'")
            lineas.append(f"        df[{col!r}] = df[{col!r}].fillna(relleno)")
        elif op == "codificar_indicadores":
            lineas.append(f"    if {col!r} in df.columns:")
            lineas.append(f"        serie = df[{col!r}].fillna('desconocido').astype(str)")
            lineas.append(f"        dummies = pd.get_dummies(serie, prefix={col!r}, prefix_sep='__', dtype=int)")
            lineas.append(f"        idx = df.columns.get_loc({col!r})")
            lineas.append(f"        df = pd.concat([df.iloc[:, :idx], dummies, df.iloc[:, idx + 1:]], axis=1)")
        elif op == "codificar_frecuencia":
            lineas.append(f"    if {col!r} in df.columns:")
            lineas.append(f"        serie = df[{col!r}].fillna('desconocido').astype(str)")
            lineas.append("        freqs = serie.value_counts(normalize=True)")
            lineas.append(f"        df[{col!r}] = serie.map(freqs).round(6)")
        elif op == "escalar_estandar":
            lineas.append(f"    if {col!r} in df.columns:")
            lineas.append(f"        serie = pd.to_numeric(df[{col!r}], errors='coerce')")
            lineas.append("        med = serie.median()")
            lineas.append("        serie = serie.fillna(0.0 if pd.isna(med) else med)")
            lineas.append("        std = float(serie.std(ddof=0))")
            lineas.append(f"        df[{col!r}] = ((serie - float(serie.mean())) / std).round(6) if std > 0 else 0.0")

    lineas.extend(
        [
            "",
            "    ruta_salida.parent.mkdir(parents=True, exist_ok=True)",
            "    df.to_csv(ruta_salida, index=False)",
            "    return df",
            "",
            "",
            'if __name__ == "__main__":',
            f'    entrada = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("{dataset_id}.csv")',
            f'    salida = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("{dataset_id}_limpio.csv")',
            "    resultado = ejecutar_etl(entrada, salida)",
            '    print(f"ETL completado: {len(resultado)} filas x {len(resultado.columns)} columnas -> {salida}")',
            "",
        ]
    )
    return "\n".join(lineas)


def aplicar_plan_etl(
    tabla: pd.DataFrame,
    dataset_id: str,
    objetivo: str,
    operaciones: list[dict[str, str]],
    eliminar_duplicados_exactos: bool = False,
    eliminar_objetivo_nulo: bool = True,
    generar_exportables: bool = False,
) -> dict[str, Any]:
    """Ejecuta un plan ETL determinista sobre una copia en memoria del DataFrame."""
    if objetivo not in tabla.columns:
        raise ErrorCSV("objetivo", f"La columna objetivo '{objetivo}' no existe en el CSV.")
    if not operaciones:
        raise ErrorCSV("operaciones", "El plan ETL debe incluir al menos una decisión de columna.")

    vistos: set[str] = set()
    operaciones_normalizadas: list[dict[str, str]] = []
    for item in operaciones:
        col = str(item.get("columna", "")).strip()
        op = str(item.get("operacion", "")).strip()
        if not col or col not in tabla.columns:
            raise ErrorCSV("operaciones", f"La columna '{col}' indicada en el plan no existe en el CSV.")
        if op not in OPERACIONES_PERMITIDAS:
            raise ErrorCSV(
                "operaciones",
                f"Operación ETL no soportada '{op}' para la columna '{col}'.",
            )
        if col == objetivo and op == "eliminar":
            raise ErrorCSV("operaciones", f"No se puede eliminar la columna objetivo '{objetivo}'.")
        if col not in vistos:
            vistos.add(col)
            operaciones_normalizadas.append({"columna": col, "operacion": op})

    df = tabla.copy()
    filas_antes = int(len(df))
    columnas_antes = int(len(df.columns))
    nulos_antes = int(df.isna().sum().sum())

    advertencias: list[str] = []
    resumen_ops: list[dict[str, Any]] = []

    filas_objetivo_nulo_eliminadas = 0
    if eliminar_objetivo_nulo:
        antes_obj = len(df)
        df = df.dropna(subset=[objetivo]).copy()
        filas_objetivo_nulo_eliminadas = int(antes_obj - len(df))
        if filas_objetivo_nulo_eliminadas > 0:
            advertencias.append(
                f"Se excluyeron {filas_objetivo_nulo_eliminadas} fila(s) con objetivo '{objetivo}' nulo."
            )

    duplicados_eliminados = 0
    if eliminar_duplicados_exactos:
        antes_dup = len(df)
        df = df.drop_duplicates().copy()
        duplicados_eliminados = int(antes_dup - len(df))
        if duplicados_eliminados > 0:
            advertencias.append(
                f"Se eliminaron {duplicados_eliminados} fila(s) duplicadas exactas por elección del usuario."
            )

    for paso in operaciones_normalizadas:
        col = paso["columna"]
        op = paso["operacion"]
        if col not in df.columns:
            continue

        if col == objetivo:
            resumen_ops.append(
                {
                    "columna": col,
                    "operacion": "conservar",
                    "detalle": "Columna objetivo preservada sin alteración.",
                    "nulos_corregidos": 0,
                }
            )
            continue

        nulos_col = int(df[col].isna().sum())

        if op == "conservar":
            resumen_ops.append(
                {
                    "columna": col,
                    "operacion": op,
                    "detalle": "Columna conservada sin modificaciones.",
                    "nulos_corregidos": 0,
                }
            )
        elif op in ("revisar", "revisar_identificador"):
            nota = (
                "Conservada marcada para revisión de dominio (sin recorte automático)."
                if op == "revisar"
                else "Posible identificador conservado; evalúa cambiarlo a 'eliminar' antes de entrenar."
            )
            advertencias.append(f"{col}: {nota}")
            resumen_ops.append(
                {
                    "columna": col,
                    "operacion": op,
                    "detalle": nota,
                    "nulos_corregidos": 0,
                }
            )
        elif op == "eliminar":
            df = df.drop(columns=[col])
            resumen_ops.append(
                {
                    "columna": col,
                    "operacion": op,
                    "detalle": "Columna excluida del conjunto transformado.",
                    "nulos_corregidos": nulos_col,
                }
            )
        elif op in ("imputar_mediana", "imputar_media"):
            numerica = pd.to_numeric(df[col], errors="coerce")
            if numerica.notna().any():
                val = float(numerica.median()) if op == "imputar_mediana" else float(numerica.mean())
                val = round(val, 4) if math.isfinite(val) else 0.0
                df[col] = numerica.fillna(val)
                etiqueta = "mediana" if op == "imputar_mediana" else "media"
                resumen_ops.append(
                    {
                        "columna": col,
                        "operacion": op,
                        "detalle": f"Imputados {nulos_col} nulo(s) con {etiqueta}={val}.",
                        "nulos_corregidos": nulos_col,
                    }
                )
            else:
                df[col] = df[col].fillna("desconocido")
                advertencias.append(
                    f"{col}: no es numérica para {op}; se imputó con 'desconocido'."
                )
                resumen_ops.append(
                    {
                        "columna": col,
                        "operacion": op,
                        "detalle": "Columna no numérica; relleno seguro con 'desconocido'.",
                        "nulos_corregidos": nulos_col,
                    }
                )
        elif op == "imputar_moda":
            modas = df[col].dropna().mode()
            relleno = modas.iloc[0] if not modas.empty else "desconocido"
            df[col] = df[col].fillna(relleno)
            resumen_ops.append(
                {
                    "columna": col,
                    "operacion": op,
                    "detalle": f"Imputados {nulos_col} nulo(s) con moda='{relleno}'.",
                    "nulos_corregidos": nulos_col,
                }
            )
        elif op == "codificar_indicadores":
            serie = df[col].fillna("desconocido").astype(str)
            unicos = serie.nunique()
            if unicos > 30:
                advertencias.append(
                    f"{col}: tiene {unicos} categorías; one-hot generó {unicos} columnas nuevas."
                )
            dummies = pd.get_dummies(serie, prefix=col, prefix_sep="__", dtype=int)
            dummies.columns = [f"{col}__{_slug_columna(c.split('__', 1)[1])}" for c in dummies.columns]
            idx = int(df.columns.get_loc(col))
            df = pd.concat([df.iloc[:, :idx], dummies, df.iloc[:, idx + 1 :]], axis=1)
            resumen_ops.append(
                {
                    "columna": col,
                    "operacion": op,
                    "detalle": f"Expandida en {len(dummies.columns)} columna(s) indicadora(s) 0/1.",
                    "nulos_corregidos": nulos_col,
                }
            )
        elif op == "codificar_frecuencia":
            serie = df[col].fillna("desconocido").astype(str)
            freqs = serie.value_counts(normalize=True)
            df[col] = serie.map(freqs).round(6)
            resumen_ops.append(
                {
                    "columna": col,
                    "operacion": op,
                    "detalle": f"Codificada por frecuencia relativa sobre {len(freqs)} categoría(s).",
                    "nulos_corregidos": nulos_col,
                }
            )
        elif op == "escalar_estandar":
            numerica = pd.to_numeric(df[col], errors="coerce")
            if numerica.notna().any():
                med = float(numerica.median())
                serie = numerica.fillna(med if math.isfinite(med) else 0.0)
                media = float(serie.mean())
                std = float(serie.std(ddof=0))
                if std > 0:
                    df[col] = ((serie - media) / std).round(6)
                    detalle = f"Estandarizada (media={round(media, 4)}, std={round(std, 4)})."
                else:
                    df[col] = 0.0
                    detalle = "Varianza cero; fijada en 0.0 tras escalado estándar."
                resumen_ops.append(
                    {
                        "columna": col,
                        "operacion": op,
                        "detalle": detalle,
                        "nulos_corregidos": nulos_col,
                    }
                )
            else:
                advertencias.append(f"{col}: no es numérica para escalar_estandar; conservada sin cambios.")
                resumen_ops.append(
                    {
                        "columna": col,
                        "operacion": op,
                        "detalle": "No numérica; conservada sin escalado.",
                        "nulos_corregidos": 0,
                    }
                )

    csv_texto = df.to_csv(index=False)
    huella = hashlib.sha256(csv_texto.encode("utf-8")).hexdigest()
    nulos_despues = int(df.isna().sum().sum())

    if any(p["operacion"] in ("imputar_mediana", "imputar_media", "imputar_moda", "codificar_frecuencia", "escalar_estandar") for p in operaciones_normalizadas):
        advertencias.append(
            "Nota metodológica: el CSV descargado aplica las transformaciones sobre el conjunto completo para exploración; al entrenar modelos definitivos, reajusta imputación y escalado solo sobre train."
        )

    resultado: dict[str, Any] = {
        "dataset_id": dataset_id,
        "objetivo": objetivo,
        "filas_antes": filas_antes,
        "filas_despues": int(len(df)),
        "columnas_antes": columnas_antes,
        "columnas_despues": int(len(df.columns)),
        "nulos_antes": nulos_antes,
        "nulos_despues": nulos_despues,
        "duplicados_eliminados": duplicados_eliminados,
        "filas_objetivo_nulo_eliminadas": filas_objetivo_nulo_eliminadas,
        "columnas_resultantes": [str(c) for c in df.columns],
        "operaciones_aplicadas": resumen_ops,
        "advertencias": advertencias,
        "muestra_filas": _serializar_muestra(df, limite=10),
        "sha256_resultado": huella,
        "archivo_original_intacto": True,
    }

    if generar_exportables:
        resultado["csv_limpio"] = csv_texto
        resultado["nombre_archivo_limpio"] = f"{dataset_id}_limpio.csv"
        resultado["script_python"] = _generar_script_python(
            dataset_id=dataset_id,
            objetivo=objetivo,
            operaciones=operaciones_normalizadas,
            eliminar_duplicados_exactos=eliminar_duplicados_exactos,
            eliminar_objetivo_nulo=eliminar_objetivo_nulo,
        )
        resultado["nombre_script"] = f"pipeline_etl_{dataset_id}.py"

    return resultado
