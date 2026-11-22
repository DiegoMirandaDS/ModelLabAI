# Preparación de datos tabulares

## Perfilado y transformaciones {#transformaciones}

Registrar esquema, tipos lógicos, valores ausentes, duplicados y dominios antes de transformar. Para faltantes numéricos, evaluar imputación por mediana ajustada sobre entrenamiento. Las categorías requieren codificación adecuada a su significado y tratamiento explícito de categorías no vistas. Un valor extremo puede ser correcto o una anomalía de captura. Investigar antes de modificar y registrar la regla aplicada. Conservar el origen y comparar conteos, tipos, cambios y supuestos antes y después.

Fuentes: [scikit-learn, preparación de datos](https://scikit-learn.org/stable/modules/preprocessing.html) y [límites y evidencia del ETL](../bloque-23-core-limites-autonomia.md).

## Duplicados, partición y fuga de información {#fuga}

Cuando los predictores son idénticos, usar un grupo por huella de predictores y mantenerlo en una sola partición, incluso si las etiquetas difieren. Excluir el objetivo de esa huella. Particionar antes de ajustar imputación, escalado o codificación aprendida. Aplicar a validación y prueba las transformaciones ajustadas con entrenamiento. Revisar que cada predictor esté disponible al momento de la predicción. Distinguir filas repetidas de identidades duplicadas.

Fuentes: [scikit-learn, fuga de información](https://scikit-learn.org/stable/common_pitfalls.html#data-leakage) y [control de predictores de ModelLab AI](../datos-prueba-iranian-churn.md).
