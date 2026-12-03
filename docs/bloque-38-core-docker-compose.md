# Bloques 37–38 · Contenerización, interfaz web y Docker Compose

## Arquitectura contenerizada

La solución separa la capa de interfaz y la API en dos contenedores independientes declarados en [`compose.yaml`](../compose.yaml):

| Servicio | Carpeta de build | Imagen fija | Puerto host:contenedor | Dependencia |
|---|---|---|---|---|
| `api` | `.` ([`Dockerfile`](../Dockerfile)) | `modellab-ai/api:0.3` | `8000:8000` | Ninguna (`HEALTHCHECK` sobre `GET /salud`) |
| `interfaz` | `./interfaz` ([`interfaz/Dockerfile`](../interfaz/Dockerfile)) | `modellab-ai/interfaz:0.3` | `8080:8000` | `api` (`condition: service_healthy`) |

Ambas imágenes usan `python:3.12-slim`, copian e instalan dependencias antes del código, ejecutan con usuario sin privilegios (`USER app`), no incluyen secretos en `ENV` ni `ARG`, declaran `HEALTHCHECK` y cuentan con su respectivo `.dockerignore`.

## Interfaz web (`interfaz/`)

[`interfaz/main.py`](../interfaz/main.py) expone la interfaz web de **ModelLab AI** y reenvía las operaciones hacia `API_URL` (por defecto `http://api:8000` dentro de la red de Compose):

- `GET /`: página web para cargar un archivo `.csv` (o usar el dataset público `iranian_churn`), revisar el perfil estadístico determinista en tabla, solicitar el plan de ETL columna por columna y la estrategia de modelado con citas, y consultar el corpus técnico (RAG).
- `GET /salud` y `GET /api/salud`: comprobación de salud de la interfaz y estado remoto de la API.
- `POST /api/perfilar`, `POST /api/recomendar` y `GET /preguntar`: endpoints proxy con respuesta uniforme HTTP `502` (`api_no_disponible`) cuando la API no está accesible.

## Secretos y configuración en ejecución

[`servicio/config.py`](../servicio/config.py) lee `ENTORNO`, `MODELO` y `GEMINI_API_KEY` de forma diferida al atender peticiones, sin exigir clave al importar ni al arrancar. `GET /salud` informa `"clave_modelo": "configurado"` o `"sin clave"` sin exponer ningún valor secreto. [`.env.example`](../.env.example) mantiene `GEMINI_API_KEY=` vacía.

## Verificaciones ejecutadas y alcance pendiente

```bash
python verificar_dockerfile.py
python verificar_dockerfile.py interfaz/Dockerfile
python buscar_secretos.py
python verificar_entrega.py
python -m pytest -q
```

Resultados comprobados en entorno local:

- `verificar_dockerfile.py` (raíz e `interfaz/Dockerfile`): **7 de 7 reglas cumplidas** en ambos archivos.
- `buscar_secretos.py`: **5 de 5 comprobaciones cumplidas** (sin secretos en archivos, `.env` ignorado y no versionado, `.env.example` sin valores secretos).
- `verificar_entrega.py`: **7 de 7 comprobaciones cumplidas** (composición con dos servicios, 6 secciones de `README.md`, 5 variables documentadas, archivos citados existentes, puertos `8000` y `8080` documentados, registro de verificación cruzada válido y auditoría de secretos).
- `pytest -q`: **147 pruebas aprobadas** (`120` Gate 2 + `24` API + `3` interfaz web en `tests/test_interfaz.py`, cubriendo flujo completo CSV → perfil → recomendación → RAG y respuesta `502` ante API caída).

**Limitación de entorno registrada:** durante la comprobación local el motor de Docker Desktop no estaba iniciado en Windows (`npipe:////./pipe/dockerDesktopLinuxEngine`), por lo que la construcción real de imágenes y la ejecución de `python verificar_imagen.py`, `python buscar_secretos.py modellab-ai/api:0.3` y `python verificar_stack.py` quedan registradas como aplazadas en [`docs/verificacion_cruzada.md`](verificacion_cruzada.md) hasta iniciar Docker Desktop.

[Verificación cruzada](verificacion_cruzada.md) · [Práctica del bloque 37](https://learning-pro.skillnest.com/mod/page/view.php?id=23490) · [Actividad core del bloque 38](https://learning-pro.skillnest.com/mod/page/view.php?id=23493)
