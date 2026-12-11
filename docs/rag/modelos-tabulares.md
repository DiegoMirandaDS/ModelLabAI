# Selección e interpretabilidad de modelos tabulares

## Familias de modelos y criterios de elección {#familias}

En datos tabulares supervisados conviene establecer primero un baseline lineal regularizado (Regresión Logística, Ridge o Lasso con escalado previo) para fijar una referencia interpretable y rápida. Los modelos de árboles impulsados (HistGradientBoosting, LightGBM, XGBoost y CatBoost) suelen superar a los modelos lineales cuando existen relaciones no lineales, interacciones entre variables o distribuciones asimétricas, además de tolerar escalas heterogéneas y, en implementaciones modernas, valores faltantes de forma nativa. Random Forest ofrece un contraste robusto con menor sensibilidad al ajuste fino de hiperparámetros, aunque suele tener mayor tamaño en memoria y latencia de inferencia que boosting bien regularizado. La elección final debe equilibrar desempeño fuera de muestra, estabilidad entre particiones, tiempo de inferencia y requisitos de explicabilidad del negocio.

Fuentes: [scikit-learn, ensemble methods](https://scikit-learn.org/stable/modules/ensemble.html) y [Grinsztajn, Oyallon y Varoquaux, Why do tree-based models still outperform deep learning on tabular data?](https://arxiv.org/abs/2207.08815).

## Interpretabilidad y explicación de variables {#interpretabilidad}

En modelos lineales escalados, el signo y la magnitud de los coeficientes resumen el efecto marginal cuando no existe colinealidad severa. En árboles y ensembles, evitar depender solo de la importancia basada en impureza (MDI), ya que favorece variables numéricas continuas y categóricas de alta cardinalidad; preferir importancia por permutación calculada sobre validación o prueba. Para analizar efectos no lineales y explicaciones individuales, complementar con gráficas de dependencia parcial (PDP/ICE) y valores SHAP sobre una muestra representativa. Toda interpretación describe asociación dentro del modelo entrenado y no implica causalidad sin diseño experimental o identificación causal.

Fuentes: [scikit-learn, permutation feature importance](https://scikit-learn.org/stable/modules/permutation_importance.html) y [Lundberg y Lee, A Unified Approach to Interpreting Model Predictions (SHAP)](https://arxiv.org/abs/1705.07874).
