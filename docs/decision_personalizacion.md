# Bloque 30 · Decisión de personalización para ModelLab AI

## 1. El problema

Queremos que ModelLab AI pueda explicar por qué recomienda una decisión de ETL y mostrar de dónde sacó el criterio. Si `Charge Amount` trae un valor fuera del rango documentado, necesitamos saber cuántas filas afecta y qué fuente respalda el tratamiento propuesto.

## 2. Resultado del método de decisión

| Qué pregunta la rúbrica | Nuestra respuesta | Por qué | Puntos |
|---|---|---|---|
| ¿La información cambia al menos una vez al mes? | Sí, como previsión | El corpus se va a ir ajustando con el uso. Cuando aparezca un artículo que aporte algo o una guía que se quede corta, podremos incorporar la fuente o corregir la explicación. Habrá meses tranquilos y otros con varios cambios. | RAG +3 |
| ¿Las respuestas tienen problemas recurrentes de formato o tono? | Aún por comprobar | Aquí importa cómo responde Gemini. Por ejemplo, si omite campos de un JSON, incumple la estructura pedida o usa un tono que se aparta de lo esperado. Tenemos tres respuestas registradas del flujo con citas. La rúbrica pide revisar veinte y encontrar al menos tres incumplimientos para marcar este criterio. | 0 |
| ¿Tenemos un dataset grande y de calidad para entrenar? | No | El laboratorio tiene doce ejemplos de clasificación de intención. Para las recomendaciones de ETL, el modelo base ya aporta conocimientos generales de ML. El corpus puede mantenerse acotado a las fuentes que ModelLab AI necesita consultar y citar. | 0 |
| ¿Necesitamos probar cambios en menos de un día? | Sí | Si una recomendación queda corta, queremos poder editar la nota, actualizar los fragmentos afectados y volver a probar esa consulta el mismo día. | RAG +2, PEFT +1 |
| ¿Necesitamos dos o más versiones del modelo? | No, por ahora | Un solo asistente puede cubrir ETL y las consultas iniciales de ML. Si más adelante ambos flujos requieren comportamientos claramente distintos, podemos plantear esa separación. | 0 |

**RAG obtiene 5 puntos, PEFT 1 y fine-tuning completo 0.** Los tres puntos por actualización del corpus se basan en cómo esperamos mantenerlo. Si las fuentes se mantienen estables, RAG sigue primero con 2 puntos. Si la revisión detecta tres o más fallos de formato o tono en veinte respuestas y se mantiene la previsión de actualización, el resultado sería RAG 5, PEFT 3 y fine-tuning completo 1.

Corregir una fuente incompleta, confusa o desactualizada encaja en la actualización del corpus. Ahí está una ventaja concreta de RAG. Podemos cambiar esa pieza y probar de nuevo la recomendación que depende de ella.

[Consigna de Skillnest](https://learning-pro.skillnest.com/mod/page/view.php?id=20440) · [Respuestas con citas](evidencias/bloque-26-citas.json) · [Laboratorio de personalización](bloque-29-practica-personalizacion.md)

## 3. Qué elegimos y por qué

**Elegimos RAG para las recomendaciones técnicas.** El modelo base aporta el contexto general de ML y nuestras notas aportan los criterios del proyecto, las fuentes y sus límites. Si corregimos la guía sobre valores fuera de dominio, basta con actualizar sus fragmentos y verificar que la respuesta usa el criterio nuevo.

Con diez preguntas sobre el corpus inicial, recuperar tres fragmentos por consulta dio 95 % de exhaustividad y 36,67 % de precisión media. Recuperar cinco subió la exhaustividad al 100 % y bajó la precisión al 24 %. Para estas preguntas, tres fragmentos son un punto de partida razonable. La revisión de las citas sigue siendo necesaria para saber si la fuente respalda lo que recomienda el asistente.

[Actualización incremental](bloque-25-indice-incremental.md) · [Evaluación de recuperación](bloque-27-evaluacion-recuperacion.md) · [Latencia y costo estimado](bloque-28-core-latencia-costo.md)

## 4. Cómo ampliaríamos el corpus

Ya tenemos cinco notas indexadas. Las primeras ampliaciones que tienen sentido son guías de ETL sobre esquemas, dominios, nulos, duplicados y comprobaciones antes y después de transformar un CSV. Para ML, empezaremos con referencias concretas que ayuden a decidir qué baseline, métricas o gráficos usar ante un problema como el desbalance. Cada incorporación debería responder una pregunta del proyecto y poder verificarse con una consulta y su cita.

[Corpus e índice](bloque-24-practica-indice.md) · [Preguntas de evaluación](evidencias/bloque-27-preguntas.json)
