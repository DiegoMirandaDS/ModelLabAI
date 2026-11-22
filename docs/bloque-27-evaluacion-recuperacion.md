# Bloque 27 · Precisión y exhaustividad de recuperación

Se etiquetaron [10 preguntas](evidencias/bloque-27-preguntas.json) leyendo las secciones del corpus antes de ejecutar el recuperador. La precisión a k divide los aciertos por k. La exhaustividad divide los aciertos por la cantidad de fragmentos etiquetados como relevantes en cada caso. La comparación usa los mismos primeros resultados por consulta para ambos valores de k y promedia cada métrica entre preguntas.

| k | Precisión media | Exhaustividad media |
|---|---:|---:|
| 3 | 36,67 % | 95 % |
| 5 | 24,00 % | 100 % |

Las dos ejecuciones con embeddings reales devolvieron los mismos resultados. Aumentar k recuperó la etiqueta relevante que faltaba y agregó contexto menos pertinente. Hay 12 etiquetas relevantes en 10 preguntas, por lo que la precisión media máxima con estas etiquetas es 40 % a k=3 y 24 % a k=5. La evaluación mide el recuperador sobre este corpus y estas preguntas.

```bash
python -m src.rag_evaluacion --verificar-repetibilidad
```

[Resultados por pregunta](evidencias/bloque-27-recuperacion.json).
