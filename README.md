# ModelLab AI

Asistente de preparación de datos y modelado tabular desarrollado en la Especialización en Desarrollo con IA Generativa de Skillnest. Combina perfilado determinista en Python con un servicio FastAPI (`servicio/`), una interfaz web (`interfaz/`) para cargar archivos CSV o el dataset público **Iranian Churn**, y recomendaciones de ETL y estrategia de modelado respaldadas por el corpus técnico en `docs/rag/`.

Operaciones principales de la API (referencia generada en [`docs/api.md`](docs/api.md) y OpenAPI en `http://127.0.0.1:8000/docs`):

- `GET /salud`: estado del servicio, entorno, modo (`simulado`/`real`) y presencia de clave sin exponer secretos.
- `GET /datasets/{dataset_id}`: ficha de un dataset público del catálogo (`iranian_churn`).
- `POST /datasets/perfilar`: perfilado determinista de un CSV cargado o de un dataset del catálogo.
- `POST /recomendar`: plan de ETL por columna y estrategia de modelado con fuentes citadas y `trace_id`.
- `POST /etl/previsualizar`: vista previa sin escritura del impacto de aplicar un plan ETL sobre el dataset.
- `POST /etl/ejecutar`: aplicación aprobada explícitamente del plan ETL devolviendo copia procesada en CSV sin alterar el origen.
- `POST /consultas`: consulta al corpus técnico `docs/rag/` con citas, seguridad en capas y abstención honesta.

## Requisitos

- Docker con Docker Compose (`docker compose version`) y motor de Docker activo.
- Puertos `8000` (API) y `8080` (interfaz web) libres en el equipo.
- Para desarrollo local, pruebas y verificadores sin Docker: Python 3.12 (la misma versión fijada en `Dockerfile`) y las dependencias de `requirements-dev.txt`.

## Instalación

Solo es necesaria para desarrollo local, pruebas automáticas o arranque sin Docker. Desde la raíz del repositorio:

```bash
git clone https://github.com/DiegoMirandaDS/ModelLabAI.git
cd ModelLabAI
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pip check
```

En Windows PowerShell, la activación del entorno es `.venv\Scripts\Activate.ps1`.

## Configuración

1. Copia la plantilla de variables:
   ```bash
   cp .env.example .env
   ```
2. Completa `.env` solo si necesitas modo real con Gemini. El archivo `.env` está excluido en `.gitignore` y nunca se versiona.

- `GEMINI_API_KEY` (secreto): clave de la API de Gemini. Vacía por defecto: el servicio arranca igual en modo simulado y `GET /salud` informa `"clave_modelo": "sin clave"`.
- `MODELO` (configuración): `simulado` (por defecto, sin clave) o `real` (usa Gemini; responde HTTP `503` si falta la clave y `PERMITIR_RESPALDO=0`).
- `PERMITIR_RESPALDO` (configuración): `0` (por defecto) o `1` para habilitar explícitamente `ModeloRespaldo` en modo real sin clave ([`docs/respaldos.md`](docs/respaldos.md)).
- `ENTORNO` (configuración): `desarrollo` (por defecto) o `produccion`.
- `GEMINI_MODEL` (configuración): modelo de generación para modo real y scripts CLI (`gemini-3.5-flash-lite`).
- `GEMINI_EMBEDDING_MODEL` (configuración): modelo de embeddings para indexación RAG en CLI (`gemini-embedding-001`).
- `API_TRAZAS_PATH` (configuración): ruta del registro operativo JSONL de la API (`salidas/api/trazas_api.jsonl`), solo con metadatos sin PII.

## Cómo arrancar

### Con Docker Compose (pila completa)

```bash
docker compose up -d --build
```

Direcciones publicadas:

- API FastAPI y Swagger UI: `http://127.0.0.1:8000/docs`
- Interfaz web (subida de CSV, perfilado, ETL/modelado y consultas RAG): `http://127.0.0.1:8080`

### En local sin Docker

Terminal 1 (API):

```bash
uvicorn servicio.main:app --host 127.0.0.1 --port 8000
```

Terminal 2 (interfaz web):

```bash
API_URL=http://127.0.0.1:8000 uvicorn interfaz.main:app --host 127.0.0.1 --port 8080
```

## Cómo comprobar que funciona

1. **Salud de contenedores:** `docker compose ps` muestra `api` e `interfaz` en estado `healthy`, y `GET http://127.0.0.1:8000/salud` responde `"estado": "ok"`.
2. **Flujo web:** abre `http://127.0.0.1:8080`, carga un `.csv` o pulsa **Cargar Iranian Churn**, revisa el perfil determinista y pulsa **Generar recomendación ETL y modelado**. En el panel RAG, pregunta *"¿Por qué se conserva el valor 10 de Charge Amount?"* y comprueba la cita de `docs/rag/iranian-churn.md`.
3. **Verificación en frío y en contenedores:**
   ```bash
   python probar_en_frio.py
   python verificar_stack.py
   ```

## Cómo detener

```bash
docker compose down
```

Detiene y elimina los contenedores y la red del proyecto sin borrar las imágenes construidas.

## Pruebas

La suite automática corre sin red ni claves externas:

```bash
python -m pytest -q
```

Verificadores ejecutables por unidad (desde la raíz):

```bash
python verificar_ficha_completa.py
python verificar_servicio.py
python verificar_dockerfile.py
python verificar_dockerfile.py interfaz/Dockerfile
python buscar_secretos.py
python verificar_entrega.py
python verificar_parciales.py
python verificar_matriz.py
python verificar_mitigaciones.py
python verificar_riesgos.py
python verificar_readme.py
python generar_api_md.py --comprobar
python verificar_transferencia.py
python verificar_decisiones.py
python medir_guion.py
python ensayo_demo.py --comprobar
python verificar_gate3.py --con-docker
```

## Decisiones técnicas

Detalle completo con alternativas descartadas y costos en [`docs/decisiones.md`](docs/decisiones.md):

- **D-01:** Perfilado estadístico determinista en Python antes de invocar la capa generativa.
- **D-02:** Recuperación léxica local con sinónimos técnicos sobre `docs/rag/` en modo simulado.
- **D-03:** Modo `MODELO=simulado` por defecto y rechazo explícito HTTP `503` en `MODELO=real` sin clave.
- **D-04:** Contratos explícitos en cada frontera y formato uniforme de errores HTTP sin eco de entrada.
- **D-05:** Defensa en capas contra inyección, fuga de datos y alucinaciones (`servicio/seguridad.py` + `servicio/fundamentacion.py`).
- **D-06:** Dos contenedores independientes (`api` e `interfaz`) y referencia viva de endpoints en `docs/api.md`.

## Limitaciones conocidas

Inventario completo trazado a sus riesgos y decisiones en [`docs/limitaciones.md`](docs/limitaciones.md):

- **LIM-01 (`R-09`):** En modo simulado, consultas en inglés o paráfrasis fuera de la tabla de sinónimos devuelven abstención segura.
- **LIM-02 (`R-01`):** El filtro léxico de entrada no detecta órdenes ofuscadas con guiones (`i-g-n-o-r-a`), acotadas en salida.
- **LIM-03 (`R-06`):** El detector mecánico de fundamentación no detecta afirmaciones agregadas sin cifras ni documentos inventados.
- **LIM-04 (`R-06`):** El detector mecánico no compara cifras escritas en letras en lugar de dígitos.

## Estructura del repositorio

- `servicio/`: servicio FastAPI (esquemas, errores, configuración, cadena modular, seguridad, fundamentación y lógica).
- `interfaz/`: aplicación web y su contenedor independiente (`interfaz/Dockerfile`, `interfaz/requirements.txt`).
- `src/`: módulos del Gate 2 (perfilado CLI, perfilador genérico CSV, chains, agente, ETL y RAG en Chroma).
- `tests/`: pruebas de regresión de Gate 2, pruebas HTTP de API e interfaz y pruebas parciales aisladas en `tests/parciales/`.
- `docs/`: ficha funcional, diagramas, referencia viva `docs/api.md`, matrices de prueba/riesgo, decisiones, limitaciones, guion (`docs/defensa.md`), respaldo (`docs/demo_respaldo.md`), informe (`docs/gate3.md`) y evidencias.
- `Dockerfile`, `.dockerignore` y `compose.yaml`: empaquetado y orquestación de ambos contenedores.
- `medir_guion.py`, `ensayo_demo.py`, `rubrica_gate3.py` y `verificar_gate3.py`: verificación de la defensa, ensayo cronometrado de la demo y evaluación integral del Gate 3.

## Problemas frecuentes

- **Puerto `8000` o `8080` ocupado (`port is already allocated`):** detén el servicio previo (`docker compose down` o `Ctrl+C` en Uvicorn) o ajusta el puerto publicado en `compose.yaml`.
- **`failed to connect to the docker API`:** inicia Docker Desktop y habilita la integración WSL2 con Ubuntu si ejecutas desde WSL.
- **`/salud` indica `"clave_modelo": "sin clave"`:** es normal sin `GEMINI_API_KEY` en `.env`. En `MODELO=simulado` todo opera sin clave; en `MODELO=real` sin clave la API devuelve HTTP `503`.
- **La interfaz devuelve HTTP `502` (`api_no_disponible`):** verifica `docker compose logs api` y que `API_URL` apunte a `http://api:8000` en `compose.yaml`.

## Documentación e historial académico

El [índice de documentación](docs/README.md) y el [índice de evidencias](docs/evidencias/README.md) enlazan las entregas del Gate 2 y del Módulo 3 (Bloques 33–45). El CSV de demostración cuenta con [atribución, licencia y huella](data/README.md).

## Uso de inteligencia artificial en el desarrollo

Durante el desarrollo de ModelLab AI se utilizaron herramientas de inteligencia artificial generativa —principalmente **Gemini 4 Neon** y **GPT 6.2 Sol**— como apoyo en tareas específicas, con revisión, adaptación y validación final a cargo del autor:

- **Diseño del frontend:** apoyo en el diseño visual, maquetación, estilos y flujo interactivo de la interfaz web (`interfaz/`).
- **Documentación:** correcciones de redacción, claridad técnica y organización de la estructura de los documentos del repositorio (`README.md` y `docs/`).
- **Investigación y fundamentos:** búsqueda y contraste de fuentes técnicas, referencias bibliográficas y metodologías aplicadas en el diseño del proyecto.

## Autor

Diego Miranda
