# Componentes de respaldo de ModelLab AI

| Componente | Pieza que reemplaza | Cómo se activa | Cómo se identifica en la salida | Condición de retiro |
|---|---|---|---|---|
| `ModeloRespaldo` (`servicio/respaldo.py`) | Llamada remota a Gemini en `MODELO=real` cuando no hay `GEMINI_API_KEY` o se agota la cuota. | Definir `MODELO=real` y `PERMITIR_RESPALDO=1` en el entorno. Por defecto está desactivado y sin clave devuelve HTTP `503`. | `modelo_usado` informa `"respaldo"` y el texto comienza con `[Respaldo local]`. | Ejecutar con `GEMINI_API_KEY` válida y cuota disponible sin `PERMITIR_RESPALDO`. |
| `ModeloSimulado` (`servicio/modelo.py`) | Generación remota con Gemini durante pruebas automáticas, contenedores en frío y demostración reproducible. | Modo por defecto (`MODELO=simulado`). | `modelo_usado` informa `"simulado"` y `GET /salud` informa `"modelo": "simulado"`. | Activar `MODELO=real` con clave vigente cuando se requiera síntesis con Gemini. |
