# Bloque 24 · Corpus técnico e índice persistido

El corpus reúne cinco notas propias sobre [Iranian Churn](rag/iranian-churn.md), [preparación tabular](rag/preparacion-etl.md), [operación del ETL](rag/operacion-etl.md), [clasificación binaria](rag/clasificacion-binaria.md) y [gráficos de diagnóstico](rag/graficos-diagnostico.md). Cada sección delimita un tema y enlaza la documentación original o la evidencia del proyecto. Las secciones extensas se dividen en fragmentos con solapamiento. El índice guarda ID, archivo de origen, título de sección y huella del texto.

Con el entorno del proyecto instalado y una clave de Gemini configurada:

```bash
python -m src.rag_indice indexar
python -m src.rag_indice contar
```

La corrida con `gemini-embedding-001` guardó **10 fragmentos de 5 documentos** en Chroma. El comando `contar` reabrió la colección en un proceso nuevo y devolvió el mismo total sin solicitar embeddings. El directorio generado `vectorstore/` se reconstruye a partir del corpus versionado.
