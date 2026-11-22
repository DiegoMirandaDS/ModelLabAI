# Bloque 31 · Trazabilidad y seguridad del RAG

Cada consulta genera un `trace_id` que conecta la creación del embedding, la recuperación, el filtrado, el consumo del modelo y el resultado. El identificador se vincula también con la medición de costo cuando se solicita. El registro operativo incluye conteos, estados y tokens reportados. Para identificar un fragmento descartado se guarda una huella de su identificador. El contexto de trazabilidad se restablece incluso si la consulta falla.

```bash
python -m src.rag "¿Por qué se conserva el valor 10 de Charge Amount?" \
  --traza salidas/rag/trazas.jsonl --registro salidas/rag/mediciones.jsonl
```

El filtro revisa los fragmentos recuperados antes de numerar las citas y construir el prompt. Reconoce patrones de instrucciones directas en español e inglés y marcadores de roles. Si descarta todo el contexto, la consulta devuelve evidencia insuficiente y se omite la llamada de generación. La detección por patrones cubre los casos ensayados. El corpus sigue sujeto a revisión de fuentes.

La corrida real registró **638 tokens de entrada y 47 de salida** con un único identificador desde el inicio hasta la respuesta citada. Las pruebas de la CLI del RAG verifican descarte, separación de consultas concurrentes y ausencia de texto crudo en los registros operativos y de medición. Se usan un documento de prueba y un correo ficticio para comprobar la privacidad.

```bash
python -m pytest tests/test_rag_trazas.py tests/test_rag_medicion.py -q
```

[Traza de la consulta real](evidencias/bloque-31-traza-rag.jsonl) · [Consigna del bloque 31](https://learning-pro.skillnest.com/mod/page/view.php?id=20443)
