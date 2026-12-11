# Validación cruzada, hiperparámetros y calibración

## Estrategias de validación cruzada {#validacion-cruzada}

Elegir el esquema de validación según la estructura real de los datos antes de entrenar modelos. Usar StratifiedKFold en clasificación con clases desbalanceadas para preservar la prevalencia en cada pliegue. Usar GroupKFold o StratifiedGroupKFold cuando existen múltiples filas por cliente, cuenta o grupos de predictores idénticos, asegurando que ninguna entidad aparezca en entrenamiento y validación a la vez. Cuando el conjunto incluye marcas de tiempo reales y se predice hacia el futuro, usar TimeSeriesSplit o cortes cronológicos hacia adelante para impedir fuga temporal. Encapsular imputación, escalado, codificación y estimador dentro de un Pipeline y ColumnTransformer para ajustar cada transformación exclusivamente con el entrenamiento de cada pliegue.

Fuentes: [scikit-learn, cross-validation](https://scikit-learn.org/stable/modules/cross_validation.html) y [scikit-learn, Pipelines and composite estimators](https://scikit-learn.org/stable/modules/compose.html).

## Ajuste de hiperparámetros y calibración {#calibracion}

Separar la búsqueda de hiperparámetros de la evaluación final manteniendo un conjunto de prueba intacto o aplicando validación cruzada anidada para evitar sesgo optimista por selección. Controlar el sobreajuste comparando sistemáticamente la brecha entre entrenamiento y validación, y priorizar regularización (profundidad máxima, mínimo de muestras por hoja, tasa de aprendizaje y early stopping) antes de aumentar complejidad. Si la decisión de negocio usa probabilidades estimadas (por ejemplo, riesgo esperado o umbrales por costo), verificar la calibración mediante Brier score y curva de calibración; cuando un modelo como gradient boosting o SVM entrega probabilidades descalibradas, aplicar calibración sigmoide (Platt scaling) o regresión isotónica sobre datos de calibración separados del entrenamiento.

Fuentes: [scikit-learn, probability calibration](https://scikit-learn.org/stable/modules/calibration.html) y [scikit-learn, tuning hyperparameters](https://scikit-learn.org/stable/modules/grid_search.html).
