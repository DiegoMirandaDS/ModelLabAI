# Gate 2 · Verificación local del bloque S1

## Reproducción

Desde un clon nuevo con Python 3.12, se instala el entorno y se configura `.env` a partir de `.env.example`. La clave de Gemini se mantiene en la configuración local.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
python -m src.rag_indice indexar
python -m src.rag_indice contar
python -m src.rag "¿Por qué se conserva el valor 10 de Charge Amount?" \
  --traza salidas/rag/trazas.jsonl --registro salidas/rag/mediciones.jsonl
python -m pytest tests/test_gate2.py -q
```

El [bloque 32](bloque-32-core-gobernanza.md) documenta los comandos y la evidencia de la aprobación y el rechazo del cambio de prompt.

## Criterios obligatorios

| Criterio | Evidencia local |
|---|---|
| Indexación, recuperación y respuesta de extremo a extremo | Un clon nuevo instaló las dependencias sin conflictos. El índice de Gemini y Chroma guardó y reabrió diez fragmentos. La segunda sincronización conservó los diez sin altas, cambios ni retiros. La consulta real con Gemini 3.5 Flash-Lite terminó correctamente. |
| Respuestas con fuente | La consulta real sobre el valor 10 de `Charge Amount` citó la sección de dominio de `iranian-churn.md`. La prueba de integración contrastó una cita de ETL con el archivo fuente. |
| Privacidad de los logs del RAG | La consulta real incluyó un dato ficticio. Ni la traza operativa ni la medición guardaron el dato, la pregunta completa o la respuesta. Ambas compartieron el mismo `trace_id`. La prueba controlada también verificó el descarte de un fragmento sospechoso antes de la generación. |
| Supervisión humana ejecutable | Una propuesta se detuvo y se rechazó. Una segunda propuesta se detuvo y se aprobó desde otro proceso. La consulta real usó el prompt aprobado en el entorno aislado, como confirma la huella registrada al inicio. |

La suite del clon pasó **120 pruebas**, incluidas las cuatro verificaciones de `tests/test_gate2.py` y dos casos de citas agrupadas. Las pruebas automáticas simulan las llamadas al proveedor y utilizan Chroma persistente y LangGraph reales. La verificación registrada del flujo completo sí utilizó Gemini.

## Cobertura de la consigna

| Requisito | Implementación y evidencia |
|---|---|
| Corpus propio, índice persistido y actualización incremental | [Indexación](bloque-24-practica-indice.md) y [sincronización del corpus](bloque-25-indice-incremental.md). |
| Fuentes citadas y precisión y exhaustividad de recuperación | [Recuperación y citas](bloque-26-practica-citas.md) y [evaluación con diez preguntas](bloque-27-evaluacion-recuperacion.md). |
| Latencia y costo de consultas reales | [Mediciones por etapa y por consulta](bloque-28-core-latencia-costo.md). |
| Decisión entre RAG, fine-tuning y PEFT | [Evaluación del caso de ModelLab AI](bloque-30-core-decision-personalizacion.md). |
| Trazabilidad, consumo y filtro del contexto | [Registro de eventos y filtrado previo a la generación](bloque-31-practica-trazabilidad.md). |
| Versiones, aprobación humana y matriz de riesgos | [Gobernanza del RAG y seis riesgos evaluados](bloque-32-core-gobernanza.md). |
| Instalación y uso de extremo a extremo | [README del repositorio](../README.md) y [resultados del ensayo](evidencias/gate-2-verificacion-local.json). |

## Autoevaluación de la rúbrica

| Dimensión | Peso | Autoevaluación | Evidencia y límite |
|---|---:|---:|---|
| RAG funcional | 25 % | 90/100 | Índice persistido, sincronización incremental y consulta real en un clon nuevo. |
| Recuperación y citación | 15 % | 85/100 | Diez preguntas etiquetadas y citas contrastadas. La muestra es pequeña y se observó una abstención adicional en la auditoría de Gemini 3.5 Flash-Lite. |
| Latencia y costo | 10 % | 90/100 | Mediciones reales por etapa y consumo por consulta. Los importes son estimaciones a tarifa pública. |
| Personalización justificada | 15 % | 90/100 | Matriz comparativa y auditoría de formato y tono con dos modelos. |
| Observabilidad | 15 % | 90/100 | Eventos y medición asociados al mismo `trace_id`, con pruebas de aislamiento y fallo. |
| Seguridad y gobernanza | 20 % | 85/100 | Filtrado previo, registro de prompts y pausa humana comprobada. La detección por patrones se limita a las variantes ensayadas. |

La autoevaluación ponderada es **88,25 %**. Es una estimación interna de la rúbrica. Los cuatro criterios obligatorios tienen evidencia de verificación local.

[Resultados del ensayo](evidencias/gate-2-verificacion-local.json) · [Rúbrica del Gate 2](https://learning-pro.skillnest.com/mod/page/view.php?id=20447) · [Verificación funcional del bloque S1](https://learning-pro.skillnest.com/mod/page/view.php?id=20448)
