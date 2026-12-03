# Ficha de Diseño Funcional

## 1. Problema de negocio
Un equipo de analítica y ciencia de datos revisa cerca de 12 conjuntos de datos tabulares nuevos al mes (estimación) antes de decidir limpieza y validación para tareas de clasificación. Hoy cada analista inspecciona a mano en hojas de cálculo o scripts aislados las dimensiones, tipos de columnas, nulos, duplicados, códigos atípicos y desbalance de la columna objetivo, lo que toma unos 90 minutos por archivo (estimación) y produce criterios heterogéneos entre integrantes del equipo. Se espera que cualquier integrante cargue un archivo CSV y obtenga en menos de 2 minutos un diagnóstico estadístico verificable, una propuesta estructurada de preparación por columna y criterios de validación documentados con respaldo técnico.

## 2. Requerimientos y alcance (MVP)
### Requerimientos funcionales
- RF-01: El usuario carga un archivo CSV (o selecciona el dataset público de demostración `iranian_churn`) en el endpoint de perfilado y recibe un diagnóstico estadístico determinista en JSON con filas, columnas, tipos, nulos, duplicados y balance del objetivo.
- RF-02: A partir del perfil estadístico y la columna objetivo, el servicio devuelve en JSON una recomendación de preparación ETL por columna y una estrategia de validación y algoritmos candidatos respaldada con fuentes citadas del corpus técnico.
- RF-03: El usuario envía una pregunta técnica al endpoint de consultas y recibe una respuesta en JSON con citas del corpus técnico y `trace_id`, o una abstención explícita con lista de fuentes vacía cuando el corpus no cubre la pregunta.
- RF-04: El servicio previsualiza las transformaciones del plan ETL propuesto y genera una copia procesada del CSV solo tras aprobación explícita del usuario, conservando intacto el archivo original.
- RF-05: Una interfaz web en un contenedor separado permite cargar un archivo CSV o el dataset de demostración, visualizar el diagnóstico automático, solicitar recomendaciones de ETL y estrategia, y consultar el asistente consumiendo la API HTTP.
- RF-06: El sistema entrena automáticamente clasificadores en producción sobre los archivos subidos y despliega un endpoint de inferencia productiva con monitoreo continuo.
- RF-07: El servicio se conecta directamente a bases de datos corporativas privadas con registros reales de clientes y autenticación SSO empresarial.

### Requerimientos no funcionales
- RNF-01: En el conjunto de 10 escenarios end-to-end ejecutados en modo simulado, al menos 9 de cada 10 peticiones HTTP responden en menos de 2 segundos.
- RNF-02: En los registros operativos generados por 10 consultas de prueba, 0 líneas almacenan el texto completo de la pregunta, fragmentos del corpus ni claves de API; solo se guardan metadatos, longitudes, conteos y `trace_id`.
- RNF-03: Siguiendo únicamente el `README.md` en un entorno limpio con Docker, la pila de servicios (API e interfaz) levanta saludable en menos de 10 minutos sin requerir clave externa en modo simulado.

### Alcance
Imprescindible: RF-01, RF-02, RF-03, RF-05
Deseable: RF-04
Fuera de alcance: RF-06 (entrenamiento productivo y MLOps exceden el presupuesto y el foco del módulo), RF-07 (exige bases corporativas y datos reales, fuera de las restricciones del programa)

## 3. Arquitectura de la solución
Diagrama: docs/diagrama_arquitectura_m3.png
- Modelo: Gemini (API) cuando `MODELO=real` con `GEMINI_API_KEY` inyectada desde Variables de entorno (.env), y modo simulado local por defecto para pruebas y demostración sin clave externa.
- Vector store: Chroma persistido en `vectorstore/` con el corpus técnico indexado desde `docs/rag/`.
- Orquestación: Perfilado Python determinista combinado con una Cadena modular (filtro de seguridad, recuperación en Chroma, fundamentación, generación con citas y supervisión de prompts con LangGraph).
- Exposición: Servicio FastAPI en el puerto 8000 con validación Pydantic y OpenAPI, consumido por la Interfaz web en el puerto 8080.
- Empaquetado: Contenedores Docker independientes (`api` e `interfaz`) orquestados con Docker Compose (`compose.yaml`), chequeos de salud y secretos fuera de la imagen.

## 4. Criterios de aceptación
- CA-01 (RF-01): Al enviar el dataset público "iranian_churn" o un CSV válido con columna objetivo al endpoint `POST /datasets/perfilar`, la respuesta HTTP es 200 y contiene los campos "filas", "columnas", "duplicados_exactos" y "objetivo".
- CA-02 (RF-01): Ante un archivo vacío, con extensión distinta de ".csv" o con una columna objetivo inexistente en `POST /datasets/perfilar`, el servicio rechaza la petición con HTTP 422 y un JSON con "codigo", "mensaje" y "campos".
- CA-03 (RF-02): Al enviar el perfil de "iranian_churn" con objetivo "Churn" a `POST /recomendar`, la respuesta HTTP 200 incluye "plan_etl", "estrategia_modelado", al menos 1 fuente en "fuentes" y un "trace_id" no vacío.
- CA-04 (RF-03): Al enviar la pregunta "¿Por qué se conserva el valor 10 de Charge Amount?" a `POST /consultas`, la respuesta HTTP 200 incluye "respuesta", "trace_id" y al menos una cita de "iranian-churn.md" en "fuentes".
- CA-05 (RF-03): Ante la pregunta "¿Cuál es el teléfono de soporte de la empresa?", que el corpus técnico no cubre, `POST /consultas` responde HTTP 200 declarando que no cuenta con respaldo en el corpus y devuelve "fuentes": [].
- CA-06 (RF-03): Al iniciar el servicio con "MODELO=real" sin definir "GEMINI_API_KEY", `POST /consultas` responde HTTP 503 con un mensaje explícito indicando la ausencia de clave configurada.
- CA-07 (RF-05): Al abrir la interfaz web en el puerto 8080, cargar el dataset "iranian_churn" y solicitar la recomendación, la pantalla renderiza la tabla de perfilado, el plan ETL y las citas devueltas por el servicio en el puerto 8000 sin errores en consola.
- CA-08 (RNF-01): Al ejecutar los 10 escenarios end-to-end en modo simulado contra la pila contenerizada, al menos 9 respuestas completan en menos de 2 segundos.
- CA-09 (RNF-02): Tras ejecutar las 10 consultas de prueba, la inspección automática de los registros confirma 0 líneas con el texto completo de preguntas, fragmentos del corpus o credenciales.
- CA-10 (RNF-03): Siguiendo únicamente el "README.md" desde un clon limpio, la pila de Docker Compose responde HTTP 200 en `GET /salud` de los puertos 8000 y 8080 en menos de 10 minutos sin configurar "GEMINI_API_KEY".

## 5. Plan de construcción por hitos
Horas disponibles: 20 h
Margen de imprevistos: 4 h
- H1 (3 h): Perfilador genérico de CSV y Servicio FastAPI con validación Pydantic, errores uniformes y modo simulado/real. Cubre: RF-01, RF-03. Se comprueba con: CA-01, CA-02, CA-06.
- H2 (2 h): Integración de la cadena modular de recomendación ETL/modelado y consultas RAG con citas sobre Chroma. Cubre: RF-02, RF-03. Se comprueba con: CA-03, CA-04, CA-05.
- H3 (3 h): Interfaz web de carga de CSV, diagnóstico y recomendaciones empaquetada junto a la API en Docker Compose con healthchecks. Cubre: RF-05, RNF-03. Se comprueba con: CA-07, CA-10.
- H4 (2 h): Pruebas parciales por componente, ejecución end-to-end en contenedores, detector de fundamentación y mitigaciones de seguridad. Cubre: RNF-01, RNF-02. Se comprueba con: CA-08, CA-09.
- H5 (6 h): Matriz de pruebas, matriz de riesgos, documentación técnica completa, prueba en frío, ensayo de demo y defensa del Gate 3. Cubre: RNF-01, RNF-02, RNF-03. Se comprueba con: CA-08, CA-09, CA-10.
