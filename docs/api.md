# Referencia de la API · ModelLab AI v0.3.0

Documento generado automáticamente ejecutando `ejemplos_api.py` contra `servicio/main.py` en modo simulado (`python generar_api_md.py`).

## Endpoints publicados (OpenAPI)

| Método | Ruta | Resumen |
|---|---|---|
| `POST` | `/consultas` | Consultar el corpus técnico de ModelLab AI con citas |
| `POST` | `/datasets/perfilar` | Perfilar un archivo CSV cargado o un dataset del catálogo |
| `GET` | `/datasets/{dataset_id}` | Consultar metadatos de un dataset público del catálogo |
| `POST` | `/etl/ejecutar` | Ejecutar plan ETL tras aprobación explícita y generar CSV limpio + script Python (RF-04) |
| `POST` | `/etl/previsualizar` | Previsualizar transformaciones ETL sin modificar el archivo original (RF-04) |
| `POST` | `/recomendar` | Generar diagnóstico, plan de ETL y estrategia de modelado con citas |
| `GET` | `/salud` | Comprobar el estado operativo del servicio |

## Ejemplos ejecutados

### E-01 · Estado operativo del servicio

- **Petición:** `GET /salud`
- **Estado HTTP:** `200`

```json
{
  "estado": "ok",
  "entorno": "desarrollo",
  "modelo": "simulado",
  "clave_modelo": "sin clave",
  "datasets_disponibles": [
    "iranian_churn",
    "saas_churn_sucio"
  ]
}
```

### E-02 · Consultar ficha de un dataset público del catálogo

- **Petición:** `GET /datasets/iranian_churn`
- **Estado HTTP:** `200`

```json
{
  "dataset_id": "iranian_churn",
  "nombre": "Iranian Churn (UCI)",
  "fuente": "https://archive.ics.uci.edu/dataset/563/iranian+churn+dataset",
  "objetivo_por_defecto": "Churn",
  "filas": 3150,
  "columnas_total": 14,
  "descripcion": "Dataset público de telecomunicaciones (3.150 registros y 14 columnas) para clasificación binaria de abandono de clientes."
}
```

### E-03 · Dataset bien formado pero inexistente (404)

- **Petición:** `GET /datasets/ventas_999`
- **Estado HTTP:** `404`

```json
{
  "codigo": "no_encontrado",
  "mensaje": "No existe el dataset 'ventas_999'."
}
```

### E-04 · Perfilar un CSV cargado por el usuario

- **Petición:** `POST /datasets/perfilar`
- **Estado HTTP:** `200`

```json
{
  "dataset_id": "clientes",
  "sha256_csv": "d862acfe3da599f87ea79ee6d20873e8708413111aed630a15652703195a3a16",
  "filas": 4,
  "columnas_total": 4,
  "duplicados_exactos": 0,
  "grupos_predictores_discordantes": 0,
  "objetivo": {
    "columna": "abandono",
    "tipo_tarea": "clasificacion_binaria",
    "nulos": 0,
    "clases_distintas": 2,
    "desbalanceado": false,
    "conteos": {
      "0": 2,
      "1": 2
    },
    "porcentajes": {
      "0": 50.0,
      "1": 50.0
    },
    "minimo": null,
    "maximo": null,
    "mediana": null
  },
  "columnas": [
    {
      "nombre": "id_cliente",
      "tipo_observado": "str",
      "tipo_logico": "posible_identificador",
      "nulos": 0,
      "nulos_pct": 0.0,
      "distintos": 4,
      "minimo": null,
      "maximo": null,
      "mediana": null,
      "valores_fuera_de_dominio": null
    },
    {
      "nombre": "edad",
      "tipo_observado": "float64",
      "tipo_logico": "numerica",
      "nulos": 1,
      "nulos_pct": 25.0,
      "distintos": 3,
      "minimo": 29.0,
      "maximo": 44.0,
      "mediana": 35.0,
      "valores_fuera_de_dominio": null
    },
    {
      "nombre": "plan",
      "tipo_observado": "str",
      "tipo_logico": "categorica",
      "nulos": 0,
      "nulos_pct": 0.0,
      "distintos": 2,
      "minimo": null,
      "maximo": null,
      "mediana": null,
      "valores_fuera_de_dominio": null
    },
    {
      "nombre": "abandono",
      "tipo_observado": "int64",
      "tipo_logico": "objetivo",
      "nulos": 0,
      "nulos_pct": 0.0,
      "distintos": 2,
      "minimo": 0.0,
      "maximo": 1.0,
      "mediana": 0.5,
      "valores_fuera_de_dominio": null
    }
  ],
  "muestra_filas": [
    {
      "id_cliente": "C01",
      "edad": 29.0,
      "plan": "basico",
      "abandono": 0
    },
    {
      "id_cliente": "C02",
      "edad": null,
      "plan": "premium",
      "abandono": 1
    },
    {
      "id_cliente": "C03",
      "edad": 44.0,
      "plan": "basico",
      "abandono": 0
    },
    {
      "id_cliente": "C04",
      "edad": 35.0,
      "plan": "premium",
      "abandono": 1
    }
  ]
}
```

### E-05 · Generar plan de ETL y estrategia de modelado con citas

- **Petición:** `POST /recomendar`
- **Estado HTTP:** `200`

```json
{
  "dataset_id": "iranian_churn",
  "objetivo": "Churn",
  "diagnostico": [
    "Dimensiones observadas: 3150 filas y 14 columnas.",
    "Objetivo 'Churn' detectado como clasificacion_binaria con desbalance de clases.",
    "No se detectaron valores nulos en las columnas evaluadas.",
    "Se detectaron 300 duplicados exactos adicionales y 14 grupos con etiquetas discordantes.",
    "Discrepancias de dominio detectadas: Charge Amount (7 fuera de dominio)."
  ],
  "plan_etl": [
    {
      "columna": "Call Failure",
      "operacion": "conservar",
      "motivo": "Sin nulos ni discrepancias de dominio; se mantienen tipo y valores observados."
    },
    {
      "columna": "Complains",
      "operacion": "codificar_indicadores",
      "motivo": "Variable categórica con 2 categorías; aplicar one-hot encoding ajustado exclusivamente sobre la partición de entrenamiento."
    },
    {
      "columna": "Subscription Length",
      "operacion": "conservar",
      "motivo": "Sin nulos ni discrepancias de dominio; se mantienen tipo y valores observados."
    },
    {
      "columna": "Charge Amount",
      "operacion": "revisar",
      "motivo": "Se detectaron 7 valor(es) fuera del dominio documentado; se conservan para revisión sin recortar ni descartar a ciegas."
    },
    {
      "columna": "Seconds of Use",
      "operacion": "conservar",
      "motivo": "Sin nulos ni discrepancias de dominio; se mantienen tipo y valores observados."
    },
    {
      "columna": "Frequency of use",
      "operacion": "conservar",
      "motivo": "Sin nulos ni discrepancias de dominio; se mantienen tipo y valores observados."
    },
    {
      "columna": "Frequency of SMS",
      "operacion": "conservar",
      "motivo": "Sin nulos ni discrepancias de dominio; se mantienen tipo y valores observados."
    },
    {
      "columna": "Distinct Called Numbers",
      "operacion": "conservar",
      "motivo": "Sin nulos ni discrepancias de dominio; se mantienen tipo y valores observados."
    },
    {
      "columna": "Age Group",
      "operacion": "conservar",
      "motivo": "Sin nulos ni discrepancias de dominio; se mantienen tipo y valores observados."
    },
    {
      "columna": "Tariff Plan",
      "operacion": "codificar_indicadores",
      "motivo": "Variable categórica con 2 categorías; aplicar one-hot encoding ajustado exclusivamente sobre la partición de entrenamiento."
    },
    {
      "columna": "Status",
      "operacion": "codificar_indicadores",
      "motivo": "Variable categórica con 2 categorías; aplicar one-hot encoding ajustado exclusivamente sobre la partición de entrenamiento."
    },
    {
      "columna": "Age",
      "operacion": "conservar",
      "motivo": "Sin nulos ni discrepancias de dominio; se mantienen tipo y valores observados."
    },
    {
      "columna": "Customer Value",
      "operacion": "conservar",
      "motivo": "Sin nulos ni discrepancias de dominio; se mantienen tipo y valores observados."
    },
    {
      "columna": "Churn",
      "operacion": "conservar",
      "motivo": "Columna objetivo del problema; se preservan sus etiquetas originales."
    }
  ],
  "estrategia_modelado": {
    "tipo_tarea": "clasificacion_binaria",
    "particion": "Partición agrupada por huella de predictores (excluyendo el objetivo) para evitar fuga y ajuste de imputación/codificación solo sobre entrenamiento.",
    "modelos_candidatos": [
      "Baseline: predictor mayoritario + Regresión Logística con class_weight='balanced'",
      "Árboles impulsados (LightGBM / HistGradientBoosting / XGBoost) para relaciones no lineales",
      "Random Forest balanceado como contraste robusto ante escalas distintas"
    ],
    "metricas_primarias": [
      "PR-AUC (Average Precision) frente a la prevalencia",
      "Recall y Precisión de la clase minoritaria",
      "F1-score con umbral ajustado en validación",
      "Matriz de confusión y ROC-AUC como contexto"
    ],
    "advertencias": [
      "Se observaron 300 filas duplicadas exactas; no eliminarlas sin verificar identidad.",
      "Hay 14 grupos con predictores idénticos y etiquetas discordantes; mantener cada grupo en una sola partición para evitar fuga.",
      "El CSV no contiene fechas individuales: no permite verificar un corte cronológico."
    ]
  },
  "fuentes": [
    "preparacion-etl.md#fuga",
    "preparacion-etl.md#transformaciones",
    "operacion-etl.md#autorizacion"
  ],
  "modelo_usado": "simulado",
  "trace_id": "<uuid-trace-id>"
}
```

### E-06 · Consultar el corpus técnico con citas

- **Petición:** `POST /consultas`
- **Estado HTTP:** `200`

```json
{
  "respuesta": "[1] Se observan siete valores 10 en Charge Amount frente al rango documentado 0–9. ModelLab AI conserva esos casos y marca la discrepancia para revisión. Recortar a 9 o borrar filas introduciría una regla sin validar. Charge Amount y Age Group se tratan como ordinales; Tariff Plan, Status y Complains son categorías. UCI describe nueve meses de predictores y el abandono a los doce meses. La ausencia de fechas individuales e identificadores comprobables limita la validación cronológica y por cliente.",
  "fuentes": [
    "iranian-churn.md#dominio"
  ],
  "trace_id": "<uuid-trace-id>",
  "modelo_usado": "simulado"
}
```

### E-07 · Entrada inválida en /consultas (422 uniforme sin eco de input)

- **Petición:** `POST /consultas`
- **Estado HTTP:** `422`

```json
{
  "codigo": "entrada_invalida",
  "mensaje": "La petición no cumple el formato esperado.",
  "campos": [
    {
      "campo": "pregunta",
      "problema": "String should have at least 3 characters"
    }
  ]
}
```

### E-08 · Previsualizar transformaciones ETL sin modificar el original (RF-04)

- **Petición:** `POST /etl/previsualizar`
- **Estado HTTP:** `200`

```json
{
  "dataset_id": "clientes",
  "objetivo": "abandono",
  "filas_antes": 4,
  "filas_despues": 4,
  "columnas_antes": 4,
  "columnas_despues": 4,
  "nulos_antes": 1,
  "nulos_despues": 0,
  "duplicados_eliminados": 0,
  "filas_objetivo_nulo_eliminadas": 0,
  "columnas_resultantes": [
    "edad",
    "plan__basico",
    "plan__premium",
    "abandono"
  ],
  "operaciones_aplicadas": [
    {
      "columna": "id_cliente",
      "operacion": "eliminar",
      "detalle": "Columna excluida del conjunto transformado.",
      "nulos_corregidos": 0
    },
    {
      "columna": "edad",
      "operacion": "imputar_mediana",
      "detalle": "Imputados 1 nulo(s) con mediana=35.0.",
      "nulos_corregidos": 1
    },
    {
      "columna": "plan",
      "operacion": "codificar_indicadores",
      "detalle": "Expandida en 2 columna(s) indicadora(s) 0/1.",
      "nulos_corregidos": 0
    },
    {
      "columna": "abandono",
      "operacion": "conservar",
      "detalle": "Columna objetivo preservada sin alteración.",
      "nulos_corregidos": 0
    }
  ],
  "advertencias": [
    "Nota metodológica: el CSV descargado aplica las transformaciones sobre el conjunto completo para exploración; al entrenar modelos definitivos, reajusta imputación y escalado solo sobre train."
  ],
  "muestra_filas": [
    {
      "edad": 29.0,
      "plan__basico": 1,
      "plan__premium": 0,
      "abandono": 0
    },
    {
      "edad": 35.0,
      "plan__basico": 0,
      "plan__premium": 1,
      "abandono": 1
    },
    {
      "edad": 44.0,
      "plan__basico": 1,
      "plan__premium": 0,
      "abandono": 0
    },
    {
      "edad": 35.0,
      "plan__basico": 0,
      "plan__premium": 1,
      "abandono": 1
    }
  ],
  "sha256_resultado": "7621fd00043dd48e23df58914beb41f36793b77c9b878f1c4c3f96320146114e",
  "archivo_original_intacto": true,
  "trace_id": "<uuid-trace-id>"
}
```

### E-09 · Ejecutar ETL tras aprobación explícita y generar CSV limpio + script (RF-04)

- **Petición:** `POST /etl/ejecutar`
- **Estado HTTP:** `200`

```json
{
  "dataset_id": "clientes",
  "objetivo": "abandono",
  "filas_antes": 4,
  "filas_despues": 4,
  "columnas_antes": 4,
  "columnas_despues": 4,
  "nulos_antes": 1,
  "nulos_despues": 0,
  "duplicados_eliminados": 0,
  "filas_objetivo_nulo_eliminadas": 0,
  "columnas_resultantes": [
    "edad",
    "plan__basico",
    "plan__premium",
    "abandono"
  ],
  "operaciones_aplicadas": [
    {
      "columna": "id_cliente",
      "operacion": "eliminar",
      "detalle": "Columna excluida del conjunto transformado.",
      "nulos_corregidos": 0
    },
    {
      "columna": "edad",
      "operacion": "imputar_mediana",
      "detalle": "Imputados 1 nulo(s) con mediana=35.0.",
      "nulos_corregidos": 1
    },
    {
      "columna": "plan",
      "operacion": "codificar_indicadores",
      "detalle": "Expandida en 2 columna(s) indicadora(s) 0/1.",
      "nulos_corregidos": 0
    },
    {
      "columna": "abandono",
      "operacion": "conservar",
      "detalle": "Columna objetivo preservada sin alteración.",
      "nulos_corregidos": 0
    }
  ],
  "advertencias": [
    "Nota metodológica: el CSV descargado aplica las transformaciones sobre el conjunto completo para exploración; al entrenar modelos definitivos, reajusta imputación y escalado solo sobre train."
  ],
  "muestra_filas": [
    {
      "edad": 29.0,
      "plan__basico": 1,
      "plan__premium": 0,
      "abandono": 0
    },
    {
      "edad": 35.0,
      "plan__basico": 0,
      "plan__premium": 1,
      "abandono": 1
    },
    {
      "edad": 44.0,
      "plan__basico": 1,
      "plan__premium": 0,
      "abandono": 0
    },
    {
      "edad": 35.0,
      "plan__basico": 0,
      "plan__premium": 1,
      "abandono": 1
    }
  ],
  "sha256_resultado": "7621fd00043dd48e23df58914beb41f36793b77c9b878f1c4c3f96320146114e",
  "archivo_original_intacto": true,
  "trace_id": "<uuid-trace-id>",
  "csv_limpio": "edad,plan__basico,plan__premium,abandono\n29.0,1,0,0\n35.0,0,1,1\n44.0,1,0,0\n35.0,0,1,1\n",
  "nombre_archivo_limpio": "clientes_limpio.csv",
  "script_python": "\"\"\"Pipeline ETL reproducible generado por ModelLab AI.\"\"\"\n\nfrom __future__ import annotations\n\nimport sys\nfrom pathlib import Path\n\nimport pandas as pd\n\n\ndef ejecutar_etl(ruta_entrada: Path, ruta_salida: Path) -> pd.DataFrame:\n    df = pd.read_csv(ruta_entrada)\n    df.columns = [\" \".join(str(c).split()) for c in df.columns]\n\n    # Excluir filas sin etiqueta objetivo (abandono)\n    df = df.dropna(subset=['abandono']).copy()\n\n    if 'id_cliente' in df.columns:\n        df = df.drop(columns=['id_cliente'])\n    if 'edad' in df.columns:\n        df['edad'] = pd.to_numeric(df['edad'], errors='coerce')\n        med = df['edad'].median()\n        df['edad'] = df['edad'].fillna(0.0 if pd.isna(med) else med)\n    if 'plan' in df.columns:\n        serie = df['plan'].fillna('desconocido').astype(str)\n        dummies = pd.get_dummies(serie, prefix='plan', prefix_sep='__', dtype=int)\n        idx = df.columns.get_loc('plan')\n        df = pd.concat([df.iloc[:, :idx], dummies, df.iloc[:, idx + 1:]], axis=1)\n\n    ruta_salida.parent.mkdir(parents=True, exist_ok=True)\n    df.to_csv(ruta_salida, index=False)\n    return df\n\n\nif __name__ == \"__main__\":\n    entrada = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(\"clientes.csv\")\n    salida = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(\"clientes_limpio.csv\")\n    resultado = ejecutar_etl(entrada, salida)\n    print(f\"ETL completado: {len(resultado)} filas x {len(resultado.columns)} columnas -> {salida}\")\n",
  "nombre_script": "pipeline_etl_clientes.py"
}
```
