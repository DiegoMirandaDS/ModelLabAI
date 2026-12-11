# Guion de la defensa técnica — ModelLab AI

Duración aproximada: ~8 minutos de exposición (más espacio para preguntas del jurado). Sirve como guía de apoyo para la presentación oral; la demostración se ejecuta en vivo.

## 1. Problema (1 min)

Un equipo de analítica y ciencia de datos revisa cerca de 12 conjuntos de datos tabulares al mes antes de definir limpieza y validación para clasificación. Hoy cada persona inspecciona dimensiones, nulos, duplicados, códigos atípicos y desbalance a mano, lo que tarda unos 90 minutos por archivo y produce criterios heterogéneos. Construí ModelLab AI para entregar en menos de dos minutos un diagnóstico estadístico verificable, una propuesta de ETL por columna y orientación respaldada con fuentes. Lo más importante no es la velocidad, sino no inventar cifras ni criterios: si el corpus no cubre una pregunta, el sistema se abstiene. El alcance cubre el dataset público `iranian_churn`, archivos CSV tabulares y el corpus técnico en `docs/rag/`, sin entrenamiento productivo ni datos privados de clientes.

## 2. Arquitectura (2 min)

El servicio se compone de dos contenedores independientes orquestados con Docker Compose (`D-06`): una API en FastAPI con Uvicorn y Pydantic en el puerto 8000, y una interfaz web en el puerto 8080 que espera a que la API esté sana. El perfilado estadístico corre en Python determinista antes de invocar cualquier capa generativa (`D-01`), evitando errores de conteo sobre los CSV. Cada consulta técnica atraviesa cuatro capas: un filtro de entrada contra inyección (`D-05`), recuperación léxica local sobre las secciones de `docs/rag/` en modo simulado (`D-02`), generación con citas y comprobación mecánica de fundamentación en salida (`D-05`). Cada frontera valida contratos explícitos y devuelve errores uniformes sin repetir la entrada del usuario (`D-04`). Por defecto opera en modo simulado para garantizar pruebas reproducibles sin red; al activar el modo real con Gemini sin clave, responde HTTP 503 en lugar de ocultar el fallo (`D-03`). La referencia `docs/api.md` se genera ejecutando 9 ejemplos reales y se comprueba automáticamente (`D-06`), respaldada por 240 pruebas automáticas en verde.

## 3. Riesgos y límites (2 min)

La matriz evalúa 9 riesgos y conviene abrir por los dos que siguen en estado parcial. El de mayor riesgo residual es `R-01`, la inyección de prompt desde la pregunta: el filtro de entrada bloquea los ataques directos e indirectos probados (`A-01` a `A-06`), pero una orden ofuscada con guiones entre letras lo evade (`A-07`, `LIM-02`), aunque la limpieza de salida acota el daño. El segundo es `R-06`, la alucinación en salida: el detector mecánico bloquea cifras y fuentes ajenas al corpus, pero no detecta afirmaciones agregadas sin dígitos (`LIM-03`) ni cifras escritas en letras (`LIM-04`). Para ambos controles mantenemos revisión manual semanal por muestreo. Además declaramos `R-09` en modo simulado: la recuperación léxica no interpreta paráfrasis amplias ni preguntas en inglés fuera de la tabla de sinónimos (`LIM-01`), hallazgo registrado en la transferencia (`T-05`). En total son 4 limitaciones declaradas y 6 decisiones documentadas con su costo.

## 4. Demo (2 min)

- PASO-1 Servicio vivo
- PASO-2 Una respuesta con su fuente
- PASO-3 Recomendación ETL y citas
- PASO-4 Un error uniforme
- PASO-5 Un ataque rechazado
- PASO-6 Una limitación a la vista
- PASO-7 Una falla honesta sin modelo

## 5. Cierre (1 min)

ModelLab AI funciona de punta a punta en contenedores, valida sus entradas, documenta sus endpoints con ejemplos reales y expone abiertamente sus límites. Con una semana adicional, priorizaría dos mejoras concretas: incorporar recuperación híbrida con sinónimos ampliados para reducir la brecha de `LIM-01` y endurecer la normalización del filtro de entrada frente a ofuscación con guiones (`LIM-02`). Lo que no cambiaría es separar el perfilado determinista en Python y fallar a la vista con HTTP 503 antes que devolver una respuesta inventada. Quedo disponible para preguntas sobre cualquiera de las 6 decisiones en `docs/decisiones.md`.

## Diapositivas

| N | Sección | Qué muestra |
|---|---|---|
| 1 | Problema | Costo actual (12 CSV/mes, 90 min/archivo) y alcance del MVP |
| 2 | Arquitectura | Dos contenedores (`api` e `interfaz`) y las cuatro capas de la cadena |
| 3 | Arquitectura | Las 6 decisiones técnicas (`D-01` a `D-06`) y su costo aceptado |
| 4 | Riesgos y límites | Riesgos parciales (`R-01`, `R-06`, `R-09`) y 4 limitaciones (`LIM-01` a `LIM-04`) |
| 5 | Demo | Siete pasos en vivo (operación, error uniforme, ataque, límite y 503) |
| 6 | Cierre | Prioridades de evolución y espacio de preguntas |
