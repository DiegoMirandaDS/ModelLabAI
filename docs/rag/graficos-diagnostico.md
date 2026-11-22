# Gráficos para diagnóstico tabular y evaluación

## Exploración del dataset {#eda}

Para Churn, usar barras de conteos con etiquetas de porcentaje y tamaño de muestra. Con variables numéricas, usar seaborn.histplot o ECDF. Para comparar subgrupos de tamaños distintos, compartir bins y normalizar por grupo. Mostrar códigos de dominio en barras discretas con etiquetas del diccionario. Para nulos, las barras de porcentaje por columna resumen el alcance. Usar color accesible, ejes con unidades y títulos que indiquen dataset, corte y si los valores son conteos o proporciones.

Fuente: [seaborn, visualización de distribuciones](https://seaborn.pydata.org/tutorial/distributions.html).

## Resultados de un clasificador {#evaluacion}

Con predicciones de un conjunto reservado, mostrar la curva precisión–recall con línea de prevalencia y average precision. Para el umbral elegido en validación, visualizar la matriz de confusión con seaborn.heatmap y mostrar conteos, clases y soporte. Reservar curvas de calibración para decisiones que utilicen probabilidades. El CSV original permite preparar gráficos exploratorios. Los gráficos de resultados requieren predicciones de un clasificador evaluado.

Fuentes: [scikit-learn, curva precisión–recall](https://scikit-learn.org/stable/auto_examples/model_selection/plot_precision_recall.html) y [seaborn, heatmap](https://seaborn.pydata.org/generated/seaborn.heatmap.html).
