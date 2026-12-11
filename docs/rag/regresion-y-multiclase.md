# Regresión tabular y clasificación multiclase

## Métricas y diagnóstico en regresión tabular {#regresion}

En problemas de regresión continua, comparar siempre contra un baseline simple (predicción de la mediana para MAE o de la media para RMSE). Reportar MAE cuando interesa el error típico en las unidades originales y se busca robustez frente a valores extremos, junto con RMSE cuando los errores grandes tienen un costo desproporcionado, complementados con R2 para medir varianza explicada relativa. Inspeccionar gráficos de residuos frente a valores predichos para detectar no linealidades, sesgo sistemático o heterocedasticidad. Si el objetivo presenta fuerte asimetría positiva (por ejemplo, montos o tiempos), evaluar TransformedTargetRegressor con transformación logarítmica y reportar las métricas finales en la escala original.

Fuentes: [scikit-learn, regression metrics](https://scikit-learn.org/stable/modules/model_evaluation.html#regression-metrics) y [scikit-learn, TransformedTargetRegressor](https://scikit-learn.org/stable/modules/generated/sklearn.compose.TransformedTargetRegressor.html).

## Clasificación multiclase y métricas agregadas {#multiclase}

En clasificación multiclase, elegir el promedio de precisión, recall y F1 según el objetivo del problema: macro promedia todas las clases por igual y expone fallos en clases minoritarias; weighted pondera por la cantidad de ejemplos de cada clase; micro agrega aciertos globales y coincide con accuracy en multiclase excluyente. Complementar con log-loss cuando importa la calidad de las probabilidades predichas entre clases y con matriz de confusión normalizada por fila para identificar pares de clases que el modelo confunde con mayor frecuencia. Ante desbalance multiclase, evaluar class_weight="balanced" y revisión por clase antes de aplicar sobremuestreo.

Fuentes: [scikit-learn, multiclass classification metrics](https://scikit-learn.org/stable/modules/model_evaluation.html#from-binary-to-multiclass-and-multilabel) y [scikit-learn, log_loss](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.log_loss.html).
