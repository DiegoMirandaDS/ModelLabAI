# Decisiones de arquitectura

Cada decisión documenta su estado, el contexto que la originó, la decisión tomada, las alternativas descartadas y el costo aceptado. El `README.md` las resume por identificador; aquí figura el detalle completo.

## D-01 Separación entre perfilado determinista en Python y capa generativa

- **Estado:** vigente
- **Contexto:** Un modelo de lenguaje puede equivocarse al contar filas, calcular porcentajes de nulos o detectar desbalance en archivos CSV subidos por usuarios.
- **Decisión:** `src/perfilador_generico.py` y `src/datos.py` calculan todas las estadísticas del CSV en Python de forma determinista antes de invocar la recomendación o el RAG.
- **Alternativas descartadas:** Enviar el CSV crudo al LLM para que estime estadísticas; se descartó por riesgo de alucinación numérica, consumo alto de tokens y posible exposición de registros individuales.
- **Costo:** Mantener un módulo de perfilado propio con validaciones de esquema y límites de tamaño (5 MB y 200 columnas).

## D-02 Recuperación léxica local en modo simulado sobre el corpus técnico

- **Estado:** vigente
- **Contexto:** El corpus técnico `docs/rag/` cuenta con dieciocho secciones Markdown y el servicio debe poder probarse y demostrarse de forma repetible sin red ni claves externas.
- **Decisión:** En `MODELO=simulado`, `servicio/cadena.py` recupera secciones directamente desde `docs/rag/` mediante normalización sin tildes, ponderación léxica IDF y tabla de sinónimos técnicos del dominio.
- **Alternativas descartadas:** Exigir embeddings remotos de Gemini en cada prueba automática; se descartó porque rompe la reproducibilidad offline y consume cuota en pruebas de regresión.
- **Costo:** No comprende paráfrasis amplias ni consultas en inglés fuera de los sinónimos declarados, lo cual queda registrado en LIM-01 y R-09.

## D-03 Modo simulado por defecto y fallo explícito HTTP 503 en modo real sin clave

- **Estado:** vigente
- **Contexto:** Quien clona el proyecto o ejecuta pruebas en contenedor debe poder arrancar sin API key, pero si pide `MODELO=real` sin clave no debe recibir respuestas simuladas en silencio.
- **Decisión:** `MODELO` toma `simulado` por defecto; si se configura `MODELO=real` sin `GEMINI_API_KEY`, el servicio responde HTTP `503` salvo que se active explícitamente `PERMITIR_RESPALDO=1`.
- **Alternativas descartadas:** Caer silenciosamente al modo simulado cuando falta la clave; se descartó porque oculta errores de despliegue en producción o demostración.
- **Costo:** Quien activa `MODELO=real` sin configurar `.env` recibe un error `503` y debe declarar explícitamente el respaldo en `docs/respaldos.md` si decide habilitarlo.

## D-04 Contratos explícitos en cada frontera y errores HTTP uniformes sin eco

- **Estado:** vigente
- **Contexto:** Las entradas HTTP (archivos CSV, nombres de columnas y preguntas) no son confiables y los errores por defecto de FastAPI mezclan formatos y devuelven el `input` enviado.
- **Decisión:** Pydantic valida los esquemas en `servicio/esquemas.py`, `servicio/contratos.py` verifica las fronteras internas de la cadena y `servicio/errores.py` responde siempre con `codigo`, `mensaje` y `campos` sin repetir el valor recibido.
- **Alternativas descartadas:** Dejar las respuestas `detail` por defecto de FastAPI; se descartó porque obliga a los clientes a manejar formatos distintos y puede exponer datos sensibles en trazas de error.
- **Costo:** Mayor código de validación y mensajes técnicos de Pydantic en inglés dentro del campo `problema`, documentados en `docs/api.md`.

## D-05 Defensa en capas contra inyección, alucinaciones y fuga de datos

- **Estado:** vigente
- **Contexto:** Una sola instrucción en el prompt no impide ataques de inyección ni garantiza que un LLM no invente cifras o documentos inexistentes.
- **Decisión:** `servicio/cadena.py` aplica filtro de inyección en entrada y en fragmentos recuperados (`servicio/seguridad.py`), limpieza de salida, verificación mecánica de fundamentación (`servicio/fundamentacion.py`) y registro de trazas solo con metadatos sin PII.
- **Alternativas descartadas:** Depender únicamente del prompt del sistema o de un modelo juez remoto; se descartaron por vulnerabilidad ante inyección y dependencia de red/costo adicional.
- **Costo:** Las reglas mecánicas no ven órdenes ofuscadas con guiones ni afirmaciones agregadas sin cifras o cifras en letras, como declaran LIM-02, LIM-03 y LIM-04.

## D-06 Dos contenedores independientes y documentación viva de la API

- **Estado:** vigente
- **Contexto:** La interfaz web no debe heredar acceso directo a `GEMINI_API_KEY` y la documentación escrita a mano tiende a quedar desactualizada frente a los endpoints reales.
- **Decisión:** `compose.yaml` separa `api` (`:8000`) e `interfaz` (`:8080`) con `depends_on: condition: service_healthy`, y `generar_api_md.py` genera y comprueba `docs/api.md` contra el servicio real.
- **Alternativas descartadas:** Empaquetar frontend y backend en una sola imagen o mantener ejemplos de API redactados a mano; se descartaron por acoplamiento de secretos y deriva documental.
- **Costo:** Mantener dos Dockerfiles y regenerar `docs/api.md` cada vez que cambie un contrato HTTP.
