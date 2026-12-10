# ModelLab AI

![Python 3.12](https://img.shields.io/badge/Python-3.12-0f766e?style=flat&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.3.0-0f766e?style=flat&logo=fastapi&logoColor=white)
![Docker Compose](https://img.shields.io/badge/Docker-Compose-2496ed?style=flat&logo=docker&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangChain_%26_LangGraph-Agente_%2B_HITL-1e293b?style=flat)
![ChromaDB](https://img.shields.io/badge/ChromaDB-RAG_Evaluado-334155?style=flat)

Asistente de preparación de datos y modelado tabular desarrollado en la Especialización en Desarrollo con IA Generativa de Skillnest. Combina perfilado estadístico determinista en Python con un servicio FastAPI (`servicio/`), una interfaz web interactiva (`interfaz/`) para cargar archivos CSV o el dataset público **Iranian Churn**, y recomendaciones de ETL y estrategia de modelado respaldadas con citas del corpus técnico en `docs/rag/`.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/capturas/interfaz-oscuro.png" />
    <source media="(prefers-color-scheme: light)" srcset="docs/capturas/interfaz-claro.png" />
    <img alt="Interfaz web de ModelLab AI con perfilado determinista sobre Iranian Churn" src="docs/capturas/interfaz-claro.png" width="100%" />
  </picture>
  <br />
  <sub>Interfaz web de ModelLab AI (adaptable automáticamente a tema claro y oscuro): carga de CSV, métricas de calidad y perfilado determinista en Python.</sub>
</p>

### Capacidades principales

| Capacidad | Implementación en el proyecto |
|---|---|
| **Perfilado determinista** | Cálculo exacto en Python de tipos, nulos, duplicados, filas discordantes y alertas de dominio antes de invocar la capa generativa (`src/perfilador_generico.py`). |
| **Interfaz web contenerizada** | Flujo guiado en 4 pasos con tema claro/oscuro, plan ETL editable, descarga de CSV limpio + script Python reproducible y panel lateral RAG (`interfaz/main.py`). |
| **Supervisión humana (HITL)** | Aprobación explícita obligatoria antes de ejecutar el ETL en web, API y CLI (`servicio/main.py`, `src/etl.py`) y pausa persistente con `interrupt()` + SQLite en LangGraph para activar versiones de prompt RAG (`src/rag_supervision.py`). |
| **RAG con citas y evaluación** | Consulta respaldada por `docs/rag/` con abstención honesta, evaluación de recuperación `Precision@k` / `Recall@k` (`src/rag_evaluacion.py`) y medición de latencia/costo (`src/rag_medicion.py`). |
| **Agente con herramientas y memoria** | Agente CLI con herramientas locales acotadas y memoria conversacional aislada por `session_id` (`src/agente.py`). |
| **Seguridad en capas** | Validación de contratos Pydantic, defensa contra inyección y fuga de datos (`servicio/seguridad.py`) y verificación mecánica de fundamentación (`servicio/fundamentacion.py`). |

### Operaciones principales de la API

Referencia viva generada en [`docs/api.md`](docs/api.md) y documentación interactiva OpenAPI en `http://127.0.0.1:8000/docs`:

| Método | Ruta | Propósito |
|---|---|---|
| `GET` | `/salud` | Estado del servicio, entorno, modo (`simulado` o `real`) y presencia de clave sin exponer secretos. |
| `GET` | `/datasets/{dataset_id}` | Ficha de un dataset público del catálogo (`iranian_churn`). |
| `POST` | `/datasets/perfilar` | Perfilado determinista de un CSV cargado o de un dataset del catálogo. |
| `POST` | `/recomendar` | Plan de ETL por columna y estrategia de modelado con fuentes citadas y `trace_id`. |
| `POST` | `/etl/previsualizar` | Vista previa sin escritura del impacto de aplicar un plan ETL sobre el dataset. |
| `POST` | `/etl/ejecutar` | Aplicación aprobada explícitamente del plan ETL devolviendo copia procesada en CSV y script Python sin alterar el origen. |
| `POST` | `/consultas` | Consulta al corpus técnico `docs/rag/` con citas, seguridad en capas y abstención honesta. |

### Recorrido visual

<table>
  <tr>
    <td width="50%" valign="top">
      <img src="docs/capturas/interfaz-oscuro.png" alt="Paso 1: Perfilado determinista en tema oscuro" width="100%" />
      <br />
      <strong>1. Perfilado determinista (tema oscuro)</strong><br />
      <sub>KPIs de filas, nulos, duplicados, filas discordantes y alertas de dominio columna por columna.</sub>
    </td>
    <td width="50%" valign="top">
      <img src="docs/capturas/recomendacion-etl.png" alt="Paso 3: Plan ETL editable y modelos sugeridos" width="100%" />
      <br />
      <strong>2. Plan ETL editable y modelado con citas</strong><br />
      <sub>Transformaciones por columna, familias de modelos, estrategia de validación, riesgos detectados y fuentes citadas.</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="docs/capturas/supervision-etl.png" alt="Paso 4: Vista previa, aprobación explícita y descarga" width="100%" />
      <br />
      <strong>3. Supervisión humana y exportación</strong><br />
      <sub>Vista previa con el archivo original intacto, casilla de aprobación explícita y descarga de CSV limpio + script Python reproducible.</sub>
    </td>
    <td width="50%" valign="top">
      <img src="docs/capturas/panel-rag.png" alt="Panel lateral del asistente RAG con citas" width="100%" />
      <br />
      <strong>4. Asistente RAG con trazabilidad</strong><br />
      <sub>Panel lateral con respuestas basadas en <code>docs/rag/</code>, citas explícitas por sección y <code>trace_id</code>.</sub>
    </td>
  </tr>
</table>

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
2. **Flujo web:** abre `http://127.0.0.1:8080`, carga un `.csv` o pulsa **Iranian Churn (UCI)**, revisa el perfil determinista y pulsa **Generar recomendación ETL y modelado**. En el panel **Asistente RAG**, pregunta *"¿Por qué se conserva el valor 10 de Charge Amount?"* y comprueba la cita de `docs/rag/iranian-churn.md`.
3. **Verificación en frío y en contenedores:**
   ```bash
   python probar_en_frio.py
   python verificar_stack.py
   ```

<details>
<summary>Ver evidencia de contenedores Docker Compose en ejecución</summary>
<br />
<p align="center">
  <img src="docs/docker_contenedores_funcionando.jpg" alt="Contenedores api-1 e interfaz-1 en ejecución en Docker Desktop" width="90%" />
</p>
</details>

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

<details>
<summary>Verificadores ejecutables por unidad (ejecutar desde la raíz)</summary>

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

</details>

## Arquitectura

La solución separa la interfaz web (`interfaz`, puerto `8080`) y la API (`api`, puerto `8000`) en dos contenedores independientes sobre la red de `compose.yaml`. El perfilado determinista y las capas de seguridad/fundamentación actúan antes y después del modelo generativo, respaldados por el corpus técnico en `docs/rag/`.

<p align="center">
  <img src="docs/diagrama_arquitectura_m3.png" alt="Diagrama de arquitectura de ModelLab AI" width="95%" />
</p>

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

| Ruta | Contenido |
|---|---|
| `servicio/` | Servicio FastAPI (esquemas, errores, configuración, cadena modular, seguridad, fundamentación y lógica). |
| `interfaz/` | Aplicación web y su contenedor independiente (`interfaz/Dockerfile`, `interfaz/requirements.txt`). |
| `src/` | Módulos del Gate 2 (perfilado CLI, perfilador genérico CSV, chains, agente con memoria, ETL, RAG en Chroma, evaluación y supervisión humana). |
| `tests/` | Pruebas de regresión de Gate 2, pruebas HTTP de API e interfaz y pruebas parciales aisladas en `tests/parciales/`. |
| `docs/` | Ficha funcional, diagramas, capturas en `docs/capturas/`, referencia viva `docs/api.md`, matrices de prueba/riesgo, decisiones, limitaciones, guion (`docs/defensa.md`), respaldo (`docs/demo_respaldo.md`), informe (`docs/gate3.md`) y evidencias. |
| `Dockerfile`, `.dockerignore`, `compose.yaml` | Empaquetado y orquestación de ambos contenedores. |
| `medir_guion.py`, `ensayo_demo.py`, `rubrica_gate3.py`, `verificar_gate3.py` | Verificación de la defensa, ensayo cronometrado de la demo y evaluación integral del Gate 3. |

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
