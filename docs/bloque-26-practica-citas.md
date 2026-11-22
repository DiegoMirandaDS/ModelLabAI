# Bloque 26 · Recuperación semántica y fuentes citadas

La consulta genera un embedding de la pregunta, recupera los fragmentos más próximos en Chroma y los pasa numerados a Gemini. El contexto conserva el archivo y el título de sección. El resultado incluye los marcadores usados y su correspondencia con el ID original. La salida se abstiene cuando el modelo indica evidencia insuficiente o presenta referencias fuera del contexto recuperado.

```bash
python -m src.rag "¿Qué hago con el código 10 de Charge Amount?"
python -m src.rag "¿Qué gráficos uso con Seaborn para comparar distribuciones de tamaños distintos?"
```

La [verificación real](evidencias/bloque-26-citas.json) cubre dos consultas temáticas y una fuera del corpus. La primera cita se contrastó con [la sección de dominio](rag/iranian-churn.md), que documenta conservar el valor 10 y señalar la discrepancia. La segunda recuperó la guía de gráficos y la tercera produjo una abstención. La comprobación automática de citas valida que cada marcador identifica un fragmento recuperado. Si Gemini agrupa referencias, por ejemplo `[1, 2]`, el servicio las presenta como `[1] [2]` y conserva ambas fuentes. Una referencia fuera del contexto produce una abstención. La revisión de contenido determina si el fragmento respalda lo afirmado.
