# Bloque 23 · Límites de autonomía de ModelLab AI

El agente analiza Iranian Churn y propone operaciones de preparación a partir del perfil por columna. El plan se previsualiza en memoria. La aplicación publica una copia con el plan, el informe y el registro de autorización. [Consigna de la actividad](https://learning-pro.skillnest.com/mod/page/view.php?id=15709).

## Herramientas y nivel de riesgo

| Herramienta expuesta al agente | Riesgo y justificación |
|---|---|
| `consultar_perfil_dataset` | Bajo. Lee el perfil agregado del CSV registrado. |
| `calcular_balance_objetivo` | Bajo. Lee y calcula los conteos y porcentajes de `Churn`. |
| `consultar_perfil_etl` | Bajo. Describe tipos observados y lógicos, calidad y contexto por columna. |
| `previsualizar_plan_etl` | Bajo. Valida y ejecuta el plan en memoria para calcular su impacto. |

## Aprobación humana

Las cuatro herramientas se ejecutan de forma autónoma por su alcance de lectura y cálculo en memoria. El riesgo medio corresponde a la escritura reversible que inicia el usuario desde la consola. `etl analizar` guarda el plan y su vista previa en un directorio nuevo. Con la ruta predeterminada, `python -m src.etl aplicar --plan salidas/analisis/plan_etl.json` autoriza explícitamente crear la copia procesada con ese plan.

Antes de escribir la copia, la CLI comprueba la huella del CSV, las decisiones por columna y su compatibilidad con el dominio y el objetivo. Un directorio existente se rechaza y el CSV de origen se conserva. El riesgo alto, definido en la actividad como escritura irreversible con impacto económico, queda fuera de las capacidades del agente y de su CLI.

## Revisión de trazas

La revisión abarca todas las ejecuciones posteriores a un cambio de herramientas o del prompt. Durante el uso regular se revisan semanalmente hasta 20 trazas recientes. Para cada ejecución se comprueba que el perfil preceda a la vista previa, que los argumentos coincidan con las columnas observadas y que la respuesta refleje el impacto calculado. Las llamadas consecutivas con los mismos argumentos, las operaciones rechazadas y las cifras que contradigan el perfil se revisan como anomalías.

La copia procesada queda asociada al registro de `aplicar` por la huella del plan y del origen. La supervisión comprueba que ambas coincidan con la vista previa y que las cifras del informe coincidan con la copia. Una escritura sin autorización registrada se trata como incidente.

## Respuesta ante comportamiento inesperado

1. Conservar la traza y reproducir la solicitud sobre la misma huella de origen.
2. Retirar la herramienta afectada del agente si repite el fallo. Apartar la copia procesada si se llegó a autorizar una ejecución afectada.
3. Corregir la validación, la descripción de la herramienta o las instrucciones según dónde se originó la discrepancia.
4. Ejecutar la prueba de regresión y regenerar una vista previa. Aplicar el plan corregido en un directorio nuevo tras revisar el impacto.

## Evidencia de ejecución

Una corrida con `gemini-3.5-flash-lite` consultó el perfil y entregó 14 decisiones. La traza registra las dos llamadas de riesgo bajo y la autorización de la escritura reversible con la misma huella de plan. Al aplicarlo se codificaron `Complains`, `Tariff Plan` y `Status` como indicadores. Se mantuvieron las 3.150 filas y los 495 positivos de `Churn`. Los siete valores fuera de dominio en `Charge Amount` quedaron señalados para revisión. La segunda aplicación generó un CSV idéntico byte por byte. La huella del original se mantuvo.

- [Traza de consulta y autorización](evidencias/bloque-23-trazas-etl.jsonl)
- [Corridas de perfil, balance y pregunta general](evidencias/orquestacion_agente.json)
- [Comandos para generar el plan, el informe y la copia](../README.md#preparación-etl)
- [Atribución y huella del CSV de origen](../data/README.md)

La suite cubre el flujo local completo, la conservación de la fuente, la imputación ajustada con entrenamiento, el tratamiento de códigos fuera de dominio y el rechazo de planes inválidos antes de escribir.
