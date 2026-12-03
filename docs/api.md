# Referencia de la API · ModelLab AI v0.3.0

Documento generado automáticamente ejecutando `ejemplos_api.py` contra `servicio/main.py` en modo simulado (`python generar_api_md.py`).

## Endpoints publicados (OpenAPI)

| Método | Ruta | Resumen |
|---|---|---|
| `POST` | `/consultas` | Consultar el corpus técnico de ModelLab AI con citas |
| `POST` | `/datasets/perfilar` | Perfilar un archivo CSV cargado o un dataset del catálogo |
| `GET` | `/datasets/{dataset_id}` | Consultar metadatos de un dataset público del catálogo |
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
    "iranian_churn"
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
      "motivo": "Variable categórica con 2 categorías; aplicar one-hot encoding ajustado sobre entrenamiento con manejo de categorías no vistas."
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
      "motivo": "Variable categórica con 2 categorías; aplicar one-hot encoding ajustado sobre entrenamiento con manejo de categorías no vistas."
    },
    {
      "columna": "Status",
      "operacion": "codificar_indicadores",
      "motivo": "Variable categórica con 2 categorías; aplicar one-hot encoding ajustado sobre entrenamiento con manejo de categorías no vistas."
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
