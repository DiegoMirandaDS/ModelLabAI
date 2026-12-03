# ModelLab AI

Asistente de preparación de datos y modelado tabular desarrollado en la Especialización en Desarrollo con IA Generativa de Skillnest. Combina perfilado determinista en Python con un servicio FastAPI, una interfaz web para cargar archivos CSV (o el dataset público **Iranian Churn**) y recomendaciones de ETL y estrategia de modelado respaldadas por el corpus técnico en `docs/rag/`.

## Requisitos

- Docker con Docker Compose (`docker compose version`) y el motor de Docker en ejecución.
- Puertos `8000` (API) y `8080` (interfaz web) libres en el equipo.
- Para desarrollo local, pruebas y scripts de verificación: Python 3.12 (verificado en WSL2 / Ubuntu) con las dependencias de `requirements-dev.txt`.

## Configuración

1. Copia el archivo de ejemplo:
   ```bash
   cp .env.example .env
   ```
2. Ajusta las variables en `.env` si necesitas modo real con Gemini. El archivo `.env` está excluido en `.gitignore` y no se versiona.

- `GEMINI_API_KEY` (secreto): clave de la API de Gemini. Puede quedar vacía: el servicio arranca en modo simulado y `GET /salud` informa `"clave_modelo": "sin clave"`.
- `MODELO` (configuración): `simulado` (por defecto, no requiere clave externa) o `real` (usa Gemini y devuelve HTTP `503` si falta `GEMINI_API_KEY`).
- `ENTORNO` (configuración): `desarrollo` o `produccion` (por defecto, `desarrollo`).
- `GEMINI_MODEL` (configuración): modelo de generación para modo real y scripts CLI (por defecto, `gemini-3.5-flash-lite`).
- `GEMINI_EMBEDDING_MODEL` (configuración): modelo de embeddings para indexación RAG en CLI (por defecto, `gemini-embedding-001`).

## Cómo arrancar

### Con Docker Compose (pila completa)

```bash
docker compose up -d --build
```

Cuando ambos contenedores queden saludables, los servicios responden en:

- API FastAPI y documentación OpenAPI: `http://127.0.0.1:8000/docs`
- Interfaz web (carga de CSV, perfilado, ETL/modelado y consultas RAG): `http://127.0.0.1:8080`

### En local sin Docker (entorno virtual)

```bash
git clone https://github.com/DiegoMirandaDS/ModelLabAI.git
cd ModelLabAI
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pip check
uvicorn servicio.main:app --host 127.0.0.1 --port 8000
```

En una segunda terminal (con `.venv` activo), para levantar también la interfaz web local apuntando a la API:

```bash
API_URL=http://127.0.0.1:8000 uvicorn interfaz.main:app --host 127.0.0.1 --port 8080
```

## Cómo comprobar que funciona

1. **Estado de contenedores:** `docker compose ps` debe mostrar `api` e `interfaz` en estado `healthy`.
2. **Flujo web:** abre `http://127.0.0.1:8080`, sube un `.csv` (o pulsa **Cargar Iranian Churn**), revisa la tabla de perfilado determinista y pulsa **Generar recomendación ETL y modelado**. También puedes enviar *"¿Por qué se conserva el valor 10 de Charge Amount?"* en el panel de consulta RAG y verificar la cita de `docs/rag/iranian-churn.md`.
3. **Verificadores automáticos (desde la raíz del repositorio):**
   ```bash
   python verificar_ficha_completa.py
   python verificar_servicio.py
   python verificar_dockerfile.py
   python verificar_dockerfile.py interfaz/Dockerfile
   python buscar_secretos.py
   python verificar_entrega.py
   python -m pytest -q
   ```
4. **Verificación completa en contenedores (con Docker en ejecución):**
   ```bash
   python verificar_stack.py
   ```

## Cómo detener

```bash
docker compose down
```

Elimina los contenedores y la red del proyecto conservando las imágenes construidas localmente.

## Problemas frecuentes

- **`Bind for 0.0.0.0:8000 failed: port is already allocated` (o puerto `8080`):** otro proceso o contenedor usa el puerto. Detén el servicio previo (`docker compose down` o `Ctrl+C` en Uvicorn) o cambia el puerto publicado a la izquierda en `compose.yaml`.
- **`failed to connect to the docker API`:** el demonio de Docker está apagado (en Windows, abre Docker Desktop y habilita la integración WSL2 si ejecutas desde Ubuntu).
- **`/salud` informa `"clave_modelo": "sin clave"`:** es el comportamiento esperado sin `GEMINI_API_KEY` en `.env`. En `MODELO=simulado` toda la app funciona sin clave; si activas `MODELO=real` sin clave, `/consultas` y `/recomendar` devuelven HTTP `503`.
- **La interfaz devuelve HTTP `502` (`api_no_disponible`):** la interfaz no alcanza `API_URL`. Revisa `docker compose logs api` y confirma que `API_URL` apunta a `http://api:8000` en `compose.yaml` (nunca `localhost` dentro de contenedores).

## Verificación cruzada y entregas del Módulo 3

- [Diseño funcional y plan por hitos (Bloques 33–34)](docs/bloque-34-core-diseno-funcional.md) · [Ficha funcional](docs/ficha_diseno_funcional.md)
- [Servicio FastAPI y pruebas HTTP (Bloques 35–36)](docs/bloque-36-core-fastapi.md) · [Registro de pruebas](docs/registro_pruebas.md)
- [Contenerización, interfaz y Compose (Bloques 37–38)](docs/bloque-38-core-docker-compose.md) · [Verificación cruzada](docs/verificacion_cruzada.md)

## Antecedentes del Gate 2 y comandos CLI

Los módulos del Gate 2 (perfilado CLI, chains LangChain, agente con herramientas, ETL en dos pasos `analizar`/`aplicar`, RAG indexado en Chroma y gobernanza de prompts) se mantienen intactos y cubiertos por la suite automática. El [ensayo del Gate 2](docs/gate-2-verificacion-local.md) y el [alcance inicial](docs/intencion-proyecto.md) detallan ese recorrido.

```bash
python -m src.demo --modo perfil
python -m src.etl analizar --dataset iranian_churn --objetivo Churn
python -m src.rag_indice indexar
python -m src.rag "¿Qué hago con el código 10 de Charge Amount?"
```

El CSV de demostración está incluido con [atribución, licencia y huella](data/README.md). El [índice de documentación](docs/README.md) y el [índice de evidencias](docs/evidencias/README.md) organizan todas las entregas anteriores.

## Autor

Diego Miranda
