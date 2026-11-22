# Bloque 25 · Actualización incremental del corpus

`python -m src.rag_indice indexar` sincroniza la colección persistida con el corpus completo. Identifica cada fragmento por archivo, ancla de sección y posición dentro de la sección. Compara la huella y la procedencia con las que ya están en Chroma. Solicita embeddings solo para fragmentos nuevos o modificados y retira las entradas ausentes. Si falla la llamada de embeddings, se conserva el índice previo. Para otro modelo de embeddings usar un directorio de índice separado.

```bash
python -m src.rag_indice indexar
python -m src.rag_indice contar
python -m pytest tests/test_rag_indice.py -q
```

La segunda indexación sobre el corpus original mantuvo los diez fragmentos y produjo cero altas, cambios o retiros. Las pruebas usan Chroma persistente y embeddings simulados para aislar y comprobar altas, actualizaciones, retiros y recuperación ante un fallo. [Operaciones de actualización en Chroma](https://docs.trychroma.com/docs/collections/update-data).
