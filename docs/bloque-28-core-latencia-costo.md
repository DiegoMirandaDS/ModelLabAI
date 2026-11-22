# Bloque 28 · Latencia y costo de consultas RAG

La medición separa el embedding de la pregunta, la búsqueda en el índice y la preparación y generación de la respuesta. Gemini reporta los tokens de generación. Para el embedding, el programa pide un conteo con el mismo modelo en una llamada separada, fuera de la latencia registrada. El registro guarda una huella de la pregunta, sin incluir su texto ni la respuesta.

```bash
python -m src.rag "¿Qué conviene hacer con el código 10 de Charge Amount y cuál es el rango documentado?" \
  --k 3 --registro salidas/rag/mediciones.jsonl
```

| Consulta | k | Embedding ms | Búsqueda ms | Generación ms | Tokens de entrada de generación | USD estimados |
|---|---:|---:|---:|---:|---:|---:|
| Dominio de Charge Amount | 3 | 967 | 10 | 1.546 | 717 | 0,0004059 |
| Clase poco frecuente | 3 | 316 | 2 | 8.990 | 750 | 0,0005274 |
| Gráficos de exploración | 3 | 311 | 2 | 946 | 669 | 0,0003137 |
| Dominio de Charge Amount | 6 | 317 | 3 | 1.527 | 1.260 | 0,0005663 |

La generación fue la etapa más lenta en las cuatro observaciones. Para la misma pregunta, agregar tres fragmentos aumentó la entrada de generación en 543 tokens. El total suma embeddings de consulta y generación a tarifa estándar publicada y excluye la indexación inicial. Los valores son estimaciones, no cargos observados. Si una tarifa o el conteo del proveedor no están disponibles, el registro deja el costo correspondiente como nulo.

[Registros de la corrida](evidencias/bloque-28-latencia-costo.jsonl) · [Tarifas de Gemini](https://ai.google.dev/gemini-api/docs/pricing).
