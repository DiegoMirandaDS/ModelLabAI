# Bloque 30 · Decisión de personalización para ModelLab AI

## 1. El problema

ModelLab AI necesita justificar sus recomendaciones de ETL y evaluación tabular con documentación verificable. Por ejemplo, ante un valor fuera de dominio en Iranian Churn, debe explicar la regla aplicable, citar su fuente y distinguirla del conteo calculado sobre el CSV.

## 2. Resultado del método de decisión

| Criterio del curso | Valor | Evidencia o supuesto | Puntos aplicados |
|---|---|---|---|
| La información cambia al menos una vez al mes | No acreditado | Las cinco notas se incorporaron juntas al repositorio. El historial disponible aún no demuestra cambios mensuales. | 0 |
| Hay problemas recurrentes de formato o tono | No acreditado | Hay tres respuestas registradas del flujo con citas. La muestra de veinte respuestas del bloque 17 corresponde al flujo previo y se evaluó con otro objetivo. Falta la muestra de veinte del flujo actual para comprobar el umbral de tres incumplimientos. | 0 |
| Hay un dataset grande y de calidad | No | Hay doce ejemplos etiquetados para el laboratorio de intención, por debajo del umbral de doscientos. Además, ese conjunto tiene una tarea distinta de la recomendación técnica con citas. | 0 |
| Se necesita iterar en menos de un día o hay presupuesto para hasta dos entrenamientos | Sí, por tiempo de iteración | Se adopta una revisión en el día como objetivo operativo. El índice actual ya permite actualizar fragmentos afectados y probar consultas en el mismo ciclo de trabajo. | +2 RAG, +1 PEFT |
| Se necesitan dos o más variantes del modelo | No | El alcance actual contempla un asistente y una configuración común. | 0 |

**Resultado base: RAG 2, PEFT 1 y fine-tuning completo 0.** El cálculo aplica cero puntos a criterios sin evidencia suficiente.

En el análisis de sensibilidad se cambió solo el criterio más incierto, el de formato o tono. Si una muestra del flujo actual acreditara tres incumplimientos en veinte respuestas, el resultado sería **PEFT 3, RAG 2 y fine-tuning completo 1**. Ese resultado señalaría un problema de consistencia que conviene comprobar como tarea específica antes de invertir en entrenamiento.

[Consigna y método de Skillnest](https://learning-pro.skillnest.com/mod/page/view.php?id=20440) · [Validación anterior de respuestas](bloque-17-core-limites-metrica.md) · [Respuestas con citas](evidencias/bloque-26-citas.json) · [Laboratorio de personalización](bloque-29-practica-personalizacion.md)

## 3. Técnica elegida y justificación

**RAG para las recomendaciones técnicas.** Permite recuperar el fragmento que respalda una decisión, citar su procedencia, actualizar una fuente por separado y abstenerse cuando el corpus carece de evidencia. El trabajo de datos consiste en seleccionar, documentar y etiquetar fuentes. El cómputo se concentra en embeddings, búsqueda y generación, con costo de consulta medido y actualización incremental del índice.

En el corpus inicial, la recuperación con `k=3` obtuvo 95 % de exhaustividad y 36,67 % de precisión media en diez preguntas. Con `k=5`, obtuvo 100 % y 24 %, respectivamente. `k=3` ofrece un punto de partida para estas consultas. La precisión y la exhaustividad se refieren a recuperación en esta muestra. La corrección de una recomendación y el respaldo de cada cita requieren revisión de contenido.

[Actualización incremental](bloque-25-indice-incremental.md) · [Evaluación de recuperación](bloque-27-evaluacion-recuperacion.md) · [Latencia y costo estimado](bloque-28-core-latencia-costo.md)

## 4. Requisitos para ejecutar y ampliar la estrategia

Ya existe un corpus de cinco notas indexadas para el ETL y el diagnóstico tabular. La ampliación prioritaria son guías citables sobre validación de esquemas y dominios, tratamiento de nulos y duplicados, y verificación de transformaciones. Para clasificación binaria, las notas iniciales de desbalance, métricas y gráficos pueden ampliarse con protocolos de validación y elección de umbral respaldados por fuentes primarias. Cada tema incorporado necesita preguntas de evaluación con fragmentos relevantes etiquetados y revisión de las citas. Los resultados predictivos y los gráficos de desempeño requieren predicciones evaluadas sobre datos reservados.

[Corpus e índice](bloque-24-practica-indice.md) · [Preguntas de evaluación](evidencias/bloque-27-preguntas.json)
