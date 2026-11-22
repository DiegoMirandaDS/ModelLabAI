# Operación del ETL de ModelLab AI

## Vista previa y aplicación {#autorizacion}

El comando `python -m src.etl analizar --dataset iranian_churn --objetivo Churn` crea un plan y un informe de vista previa. Las herramientas del agente perfilan y previsualizan. El usuario ejecuta `python -m src.etl aplicar --plan salidas/analisis/plan_etl.json` para autorizar una copia procesada. La CLI valida huella, columnas y operaciones antes de escribir. Conserva el origen y rechaza una salida existente. El resultado incluye informe y registro de autorización.

Fuente: [límites de autonomía y evidencia del bloque 23](../bloque-23-core-limites-autonomia.md).

## Controles y trazabilidad de la copia {#controles}

Verificar que el CSV original conserva su huella, que el plan corresponde al origen y que los conteos de filas y etiquetas coinciden con el informe. En la corrida documentada se conservaron 3.150 filas y 495 casos positivos. La copia codificó Complains, Tariff Plan y Status como indicadores y señaló siete códigos fuera de dominio. Dos aplicaciones produjeron el mismo contenido. La revisión de trazas contrasta operaciones, argumentos y cifras con el perfil calculado.

Fuente: [límites de autonomía y evidencia del bloque 23](../bloque-23-core-limites-autonomia.md).
