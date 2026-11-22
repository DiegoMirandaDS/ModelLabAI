# Bloque 29 · Laboratorio de personalización

La tarea es clasificar solicitudes de ModelLab AI y producir un objeto JSON con el campo `intencion`. El conjunto contiene 12 ejemplos de elaboración propia: cuatro de preparación, cuatro de modelado y cuatro de consulta. Usa las tres categorías del enrutamiento actual. El conjunto sirve para verificar formato, balance y validación.

```bash
python -m src.dataset_tuning
python -m pytest tests/test_dataset_tuning.py -q
```

La ejecución local validó los doce ejemplos y los convirtió a objetos `TuningExample` del SDK. Una prueba altera la clave de salida y duplica una entrada con diferencias de espacios y mayúsculas. El validador encontró los dos problemas.

El modelo configurado `gemini-3.5-flash-lite` reportó generación, conteo de tokens, caché y generación por lotes como acciones disponibles. La evidencia del laboratorio corresponde a preparación y validación local del dataset. [Formato e implementación](../src/dataset_tuning.py).
