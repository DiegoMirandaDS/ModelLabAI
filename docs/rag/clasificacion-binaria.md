# Clasificación binaria y desbalance de clases

## Baseline y clases muy poco frecuentes {#desbalance}

Contar positivos y negativos por partición. Comparar un predictor mayoritario y una regresión logística como referencias iniciales para datos tabulares. Si hay muy pocos positivos, revisar etiquetas y cobertura, reducir la cantidad de pliegues si procede y reportar variabilidad entre particiones. Comparar ponderación de clases y remuestreo dentro de cada entrenamiento. Validación y prueba conservan la prevalencia original. En Iranian Churn, la referencia mayoritaria obtiene aproximadamente 84,29 % de accuracy y detecta cero abandonos.

Fuentes: [scikit-learn, métricas de clasificación](https://scikit-learn.org/stable/modules/model_evaluation.html) y [imbalanced-learn, fuga por remuestreo](https://imbalanced-learn.org/stable/common_pitfalls.html).

## Métricas y elección de umbral {#metricas}

Reportar soporte, matriz de confusión, precisión y recall de la clase positiva. La curva precisión–recall y average precision resumen el ranking cuando interesa detectar casos poco frecuentes. Comparar la curva con la prevalencia. Usar precisión a un recall mínimo o recall a una precisión mínima si existe una restricción operativa. Elegir umbral en validación según costos de falsos positivos y negativos, y evaluarlo en prueba. Accuracy y ROC-AUC sirven como contexto junto con métricas de la minoría. F1 sirve cuando el compromiso entre precisión y recall refleja el objetivo.

Fuentes: [scikit-learn, precisión–recall](https://scikit-learn.org/stable/auto_examples/model_selection/plot_precision_recall.html) y [Saito y Rehmsmeier, artículo original en PDF](https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0118432&type=printable).
