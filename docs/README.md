# Documentación de ModelLab AI

El código se organiza en `servicio/` (API FastAPI), `interfaz/` (aplicación web) y `src/` (módulos CLI, agente, ETL y RAG), las pruebas en `tests/`, los documentos técnicos en `docs/` y los registros de ejecución en `docs/evidencias/`. Las pruebas se ejecutan desde la raíz con `python -m pytest`; las ubicaciones exactas de las cores figuran en sus documentos.

## Producto y datos de prueba

- [Alcance y responsabilidades](intencion-proyecto.md): funciones implementadas y separación entre Python, Gemini y LangChain.
- [Iranian Churn: datos reales de prueba](datos-prueba-iranian-churn.md): origen, controles de calidad y decisiones de uso para la demostración de los bloques 15–21.

## Actividades del curso

| Bloque y actividad | Documento | Contenido |
|---|---|---|
| 13 · Ensayo de rate limit | [Ensayo real](ensayo-bloque-13.md) | HTTP 429, reintentos, esperas y consumo |
| 14 · Core | [Pruebas del cliente](entrega-bloque-14.md) | Requisitos y resultados de la entrega original |
| 15 · Práctica / 16 · Métricas | [Evaluación de texto](bloques-15-16-evaluacion-texto.md) | Limpieza, comparación antes/después y métricas sobre respuestas reales |
| 17 · Core | [Límites de la métrica](bloque-17-core-limites-metrica.md) | Revisión cualitativa de 10 casos entre 20 respuestas |
| 18 · Práctica | [Chain de tres pasos](bloque-18-practica-chain-tres-pasos.md) | Diagnóstico, preparación y estrategia |
| 19 · Enrutamiento | [Rutas según intención](bloque-19-enrutamiento-condicional.md) | Preparación, modelado y aclaración |
| 20 · Core | [Verificación y errores](bloque-20-core-verificacion-orquestacion.md) | Fallbacks, protección general y pruebas |
| 21 · Práctica | [Agente con herramientas](bloque-21-practica-agente-herramientas.md) | Consulta de perfil, balance del objetivo y trazas |
| 23 · Core | [Límites de autonomía del agente](bloque-23-core-limites-autonomia.md) | Riesgo, autorización del ETL y revisión de trazas |
| 24 · Práctica | [Corpus técnico e índice](bloque-24-practica-indice.md) | Documentos, fragmentos y persistencia |
| 25 · Réplica guiada | [Actualización incremental](bloque-25-indice-incremental.md) | Altas, cambios y retiros de fragmentos |
| 26 · Práctica | [Recuperación y citas](bloque-26-practica-citas.md) | Fuentes por sección y abstención |
| 27 · Evaluación | [Precisión y exhaustividad](bloque-27-evaluacion-recuperacion.md) | Comparación de k sobre preguntas etiquetadas |
| 28 · Core | [Latencia y costo del RAG](bloque-28-core-latencia-costo.md) | Tiempos, tokens y costo estimado por consulta |
| 29 · Práctica | [Laboratorio de personalización](bloque-29-practica-personalizacion.md) | Dataset de intención, balance y validación |
| 30 · Core | [Decisión de personalización](bloque-30-core-decision-personalizacion.md) | Matriz de estrategias, sensibilidad y alcance del corpus |
| 31 · Práctica | [Trazabilidad y seguridad del RAG](bloque-31-practica-trazabilidad.md) | Eventos por consulta, consumo y filtrado de contexto |
| 32 · Core | [Versionado y supervisión](bloque-32-core-gobernanza.md) | Prompts aprobados, decisiones persistentes y matriz de riesgos |
| S1 · Gate 2 | [Verificación local](gate-2-verificacion-local.md) | Clon limpio, criterios obligatorios y autoevaluación |
| 33–34 · Core | [Diseño funcional y plan por hitos](bloque-34-core-diseno-funcional.md) | [Ficha funcional](ficha_diseno_funcional.md), diagrama M3, [revisión del alcance](revision_alcance.md) y verificadores |
| 35–36 · Core | [Servicio FastAPI y pruebas HTTP](bloque-36-core-fastapi.md) | Perfilador genérico, API validada, errores uniformes y [registro HTTP](registro_pruebas.md) |
| 37–38 · Core | [Contenerización, interfaz y Compose](bloque-38-core-docker-compose.md) | Interfaz web, Dockerfiles, `compose.yaml`, secretos y [verificación cruzada](verificacion_cruzada.md) |
| 39–41 · Core | [Integración E2E y pruebas parciales](bloque-41-core-integracion-e2e.md) | Cadena modular, [pruebas parciales](pruebas_parciales.md), [bitácora](bitacora_ajustes.md), [respaldos](respaldos.md) y [registro](registro_ejecucion.md) |
| 42–43 · Core | [QA, fundamentación y seguridad](bloque-43-core-qa-seguridad.md) | [Matriz de pruebas](matriz_pruebas.md), [alucinaciones](registro_alucinaciones.md), mitigaciones y [riesgos](matriz_riesgos.md) |
| 44–45 · Core | [Documentación técnica y transferencia](bloque-45-core-documentacion-transferencia.md) | [Referencia API](api.md), [decisiones](decisiones.md), [limitaciones](limitaciones.md), [diario de fricción](diario_de_friccion.md) y prueba en frío |
| S2 · Gate 3 | [Informe del Gate 3](gate3.md) | [Guion de defensa](defensa.md), [presentación ejecutiva](presentacion_gate3.pdf), [respaldo de demo](demo_respaldo.md), `medir_guion.py`, `ensayo_demo.py` y `verificar_gate3.py` |

## Evidencias e integración inicial

[Índice de evidencias](evidencias/README.md): identifica el bloque, el dataset y el contenido de cada registro.

La integración inicial y las decisiones de octubre de 2026 se conservan como antecedentes: [petición HTTP exitosa](evidencia_api.md), [selección de Gemini](decision-arquitectura.md) y [benchmark de modelos](comparacion_modelos.md). Los diagramas históricos acompañan a la decisión de arquitectura.

Referencia de estructura y ejemplos: [repositorio de ayudantías](https://github.com/SebaPobando/Proyecto-IA-Ayudantias). Los requisitos de cada actividad se enlazan en su documento.
