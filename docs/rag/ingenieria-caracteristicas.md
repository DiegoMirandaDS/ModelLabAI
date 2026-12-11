# Ingeniería de características, escalado y valores atípicos

## Codificación y escalado de variables {#escalado-codificacion}

Aplicar OneHotEncoder con handle_unknown="ignore" para variables categóricas nominales de baja cardinalidad, evitando introducir órdenes artificiales y protegiendo la inferencia ante categorías no vistas. Reservar OrdinalEncoder únicamente para variables con jerarquía intrínseca verificada o árboles capaces de partir códigos ordenados. Los modelos lineales, KNN, SVM y redes neuronales requieren escalado numérico: usar StandardScaler cuando las distribuciones son moderadamente simétricas y RobustScaler (mediana y rango intercuartílico) cuando persisten valores atípicos. Para variables estrictamente positivas con fuerte asimetría a la derecha, evaluar transformación logarítmica (log1p) o Yeo-Johnson ajustadas siempre solo sobre el conjunto de entrenamiento.

Fuentes: [scikit-learn, preprocessing data](https://scikit-learn.org/stable/modules/preprocessing.html) y [scikit-learn, OneHotEncoder](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.OneHotEncoder.html).

## Alta cardinalidad, outliers y variables temporales {#cardinalidad-outliers}

Cuando una columna categórica presenta alta cardinalidad, evitar expandir cientos de columnas binarias dispersas: agrupar categorías infrecuentes (min_frequency), usar codificación por frecuencia o aplicar TargetEncoder con suavizado y validación interna por pliegues para evitar fuga del objetivo. Ante valores atípicos (outliers), distinguir primero errores de medición o captura frente a eventos extremos legítimos del negocio; documentar cualquier recorte o winsorización con umbrales estimados únicamente en entrenamiento y nunca borrar filas a ciegas en prueba. Si existen columnas de fecha, extraer atributos informativos (antigüedad, día de la semana, estacionalidad cíclica con seno y coseno) comprobando que ninguna característica incorpore información posterior al instante de predicción.

Fuentes: [scikit-learn, TargetEncoder](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.TargetEncoder.html) y [scikit-learn, common pitfalls](https://scikit-learn.org/stable/common_pitfalls.html).
