# Bloque 30 · Decisión de personalización para ModelLab AI

## 1. El problema

ModelLab AI debe explicar por qué recomienda una decisión de ETL y mostrar de dónde sale el criterio. Si `Charge Amount` trae un valor fuera del rango documentado, el perfil del CSV indica cuántas filas afecta y la documentación respalda el tratamiento propuesto.

## 2. Resultado del método de decisión

| Qué pregunta la rúbrica | Respuesta | Por qué | Puntos |
|---|---|---|---|
| ¿La información cambia al menos una vez al mes? | Sí, como previsión | El corpus se ajustará con el uso. Un artículo nuevo puede aportar un criterio y una recomendación poco clara puede indicar que hace falta corregir una guía. Habrá meses tranquilos y otros con varios cambios. | RAG +3 |
| ¿Las respuestas tienen problemas recurrentes de formato o tono? | No, en la muestra | Se revisaron veinte respuestas por modelo con Gemini 3.6 Flash y Gemini 3.5 Flash-Lite. Cada modelo agrupó citas como `[1, 2]` en un caso y obtuvo cero fallos de tono. La rúbrica considera recurrente el problema a partir de tres respuestas en la misma muestra. | 0 |
| ¿Hay un dataset grande y de calidad para entrenar? | No | El laboratorio tiene doce ejemplos de clasificación de intención. El modelo base aporta conocimientos generales de ML y el corpus se reserva para las fuentes concretas que el proyecto necesita consultar y citar. | 0 |
| ¿Hace falta probar cambios en menos de un día? | Sí | Si una guía queda corta, se puede editar la nota, actualizar los fragmentos afectados y volver a probar la consulta el mismo día. | RAG +2, PEFT +1 |
| ¿Hacen falta dos o más versiones del modelo? | No, por ahora | Un solo asistente cubre ETL y las consultas iniciales de ML. Si ambos flujos llegan a necesitar comportamientos claramente distintos, se puede evaluar la separación. | 0 |

**RAG obtiene 5 puntos, PEFT 1 y fine-tuning completo 0.** Los tres puntos por actualización del corpus reflejan cómo se prevé mantenerlo. Si las fuentes se mantienen estables, RAG sigue primero con 2 puntos.

La revisión del 22 de noviembre de 2026 usó la misma muestra de dieciocho consultas sobre el corpus y dos fuera de su cobertura, con `k=3`. Se comprobó que las respuestas usaran citas individuales y que las abstenciones llegaran como `INSUFICIENTE`. También se revisó que el tono fuera claro, profesional y en español. Gemini 3.6 Flash dio el estado esperado en las veinte consultas. Gemini 3.5 Flash-Lite lo dio en diecinueve y se abstuvo ante la pregunta sobre filas duplicadas, a pesar de que el corpus cubre ese tema. Esa abstención afecta la cobertura de la respuesta.

En la prueba de disponibilidad, `gemini-3.1-pro-preview` y `gemini-3.5-flash` devolvieron HTTP 429 y `gemini-3.8-flash` devolvió HTTP 503. `gemini-3.6-flash` completó la muestra y devolvió un error de cuota en la consulta de comprobación posterior. `gemini-3.5-flash-lite` completó la muestra y la comprobación desde la configuración local, por lo que quedó como modelo de uso.

[Consigna de Skillnest](https://learning-pro.skillnest.com/mod/page/view.php?id=20440) · [Respuestas y revisión de formato y tono](evidencias/bloque-30-formato-tono.json) · [Laboratorio de personalización](bloque-29-practica-personalizacion.md)

## 3. Técnica elegida y justificación

**Se eligió RAG para las recomendaciones técnicas.** El modelo base aporta el contexto general de ML y las notas aportan los criterios del proyecto, las fuentes y sus límites. Si se corrige la guía sobre valores fuera de dominio, basta con actualizar sus fragmentos y comprobar que la respuesta usa el criterio nuevo.

Con diez preguntas sobre el corpus inicial, recuperar tres fragmentos por consulta dio 95 % de exhaustividad y 36,67 % de precisión media. Recuperar cinco subió la exhaustividad al 100 % y bajó la precisión al 24 %. Tres fragmentos son un punto de partida razonable para estas consultas. Para comprobar que una recomendación está justificada, se revisa el contenido de la fuente citada.

[Actualización incremental](bloque-25-indice-incremental.md) · [Evaluación de recuperación](bloque-27-evaluacion-recuperacion.md) · [Latencia y costo estimado](bloque-28-core-latencia-costo.md)

## 4. Ampliación del corpus

Ya hay cinco notas indexadas. La primera ampliación se centra en guías de ETL sobre esquemas, dominios, nulos, duplicados y comprobaciones antes y después de transformar un CSV. Para ML, conviene incorporar referencias concretas que ayuden a elegir un baseline, métricas o gráficos ante problemas como el desbalance. Cada incorporación debería responder una pregunta del proyecto y poder verificarse con una consulta y su cita.

[Corpus e índice](bloque-24-practica-indice.md) · [Preguntas de evaluación](evidencias/bloque-27-preguntas.json)
