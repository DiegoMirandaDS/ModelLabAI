# Bloque 32 · Versionado y supervisión del RAG

## Registro de prompts

El RAG tiene dos versiones registradas. Cada versión identifica el texto exacto mediante una huella SHA-256.

| Versión | Cambio |
|---|---|
| `v1` | Versión de referencia con citas numeradas y abstención cuando el corpus carece de evidencia. |
| `v2` | Pide una referencia individual por fuente y explicita cómo actuar frente a fuentes discrepantes. Parte del problema de citas agrupadas observado en el bloque 30. |

## Supervisión humana

Activar una versión afecta todas las consultas siguientes del RAG. Por ese alcance, LangGraph detiene la propuesta con `interrupt()` y muestra la huella y el diff. La pausa se conserva en SQLite y se puede retomar desde otro proceso. La decisión exige una acción explícita. La aprobación activa la versión si la revisión de base sigue vigente. El rechazo conserva el prompt activo. Una propuesta que quedó obsoleta tampoco puede reemplazar una revisión posterior.

```bash
python -m src.rag_supervision estado
python -m src.rag_supervision proponer v2
python -m src.rag_supervision resolver ID_DE_LA_PROPUESTA aprobar
python -m src.rag_supervision historial
```

Para ejercer el camino de rechazo se usa `rechazar` en el comando de resolución. La consulta lee la versión activa de la misma base y registra su huella al inicio. La base está en `salidas/rag/gobernanza.sqlite3` por defecto. Una revisión aislada puede usar `--archivo` en el comando de supervisión y apuntar al mismo archivo con `--gobernanza` al consultar el RAG.

El ensayo abrió dos propuestas en procesos separados. La primera se rechazó y conservó `v1`. La segunda se aprobó y activó `v2` en una base aislada. También se probó que una decisión repetida se mantiene y que una propuesta obsoleta se bloquea.

## Matriz de riesgos

Probabilidad e impacto se estiman de 1 a 5 para el uso actual de ModelLab AI. El puntaje es su producto. De 1 a 3 se considera bajo, de 4 a 8 medio, de 9 a 14 alto y desde 15 crítico. La columna «Al límite» indica que cambiar un solo punto de probabilidad o impacto cambiaría la categoría.

| Riesgo | Probabilidad | Impacto | Puntaje | Categoría | Al límite | Control y supervisión |
|---|---:|---:|---:|---|---|---|
| Un fragmento induce al RAG a seguir instrucciones del corpus y cambia la recomendación. | 4 | 4 | 16 | Crítico | Sí | Filtrado antes de generar y abstención sin contexto limpio (31). Antes de aprobar un prompt se revisa una consulta con un fragmento descartado y se confirma que la cita corresponde a una fuente limpia. |
| Una versión nueva genera citas inválidas en varias consultas. | 3 | 4 | 12 | Alto | Sí | Registro por huella, diff y activación supervisada (32). La persona que aprueba revisa ejemplos con una fuente, varias fuentes y una pregunta fuera del corpus. |
| Una pregunta con datos personales queda en un log operativo. | 2 | 5 | 10 | Alto | Sí | Registros por conteos y verificación con datos ficticios (31). La revisión previa a una activación incluye inspeccionar la traza de la prueba y rechazar el cambio ante exposición de texto crudo. |
| Una imputación usa información del conjunto de prueba y distorsiona la evaluación posterior. | 2 | 4 | 8 | Medio | Sí | Ajuste de imputación sobre entrenamiento, revisión de la vista previa y autorización de la copia ETL (23). |
| La cuota de Gemini interrumpe la generación de una recomendación. | 3 | 2 | 6 | Medio | Sí | Registro del fallo por tipo, salida controlada y evidencia de disponibilidad por modelo (30 y 31). |
| Una consulta recupera una nota que ya fue retirada del corpus. | 1 | 2 | 2 | Bajo | Sí | Sincronización incremental que retira identificadores ausentes del corpus (25). |

[Comprobación de pausa, aprobación y rechazo](evidencias/bloque-32-supervision.json) · [Revisión de citas del bloque 30](evidencias/bloque-30-formato-tono.json) · [Consigna del bloque 32](https://learning-pro.skillnest.com/mod/page/view.php?id=20446)
