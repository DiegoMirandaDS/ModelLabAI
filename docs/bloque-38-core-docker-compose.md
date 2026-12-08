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

## Verificaciones ejecutadas

```bash
python verificar_dockerfile.py
python verificar_dockerfile.py interfaz/Dockerfile
python buscar_secretos.py modellab-ai/api:0.3
python buscar_secretos.py modellab-ai/interfaz:0.3
python verificar_imagen.py modellab-ai/api:0.3
python verificar_stack.py
python verificar_entrega.py
python -m pytest -q
```

Resultados comprobados en contenedores Docker (Docker Engine 29.6.2, Docker Compose v5.3.1):

- `verificar_dockerfile.py` (raíz e `interfaz/Dockerfile`): **7 de 7 reglas cumplidas** en ambos archivos.
- `buscar_secretos.py` sobre `modellab-ai/api:0.3` y `modellab-ai/interfaz:0.3`: **5 de 5 comprobaciones cumplidas** en ambas imágenes (sin secretos en archivos, `.env` ignorado y no versionado, `.env.example` limpio y `SEC-5` sin secretos en capas ni entorno de imagen).
- `verificar_imagen.py modellab-ai/api:0.3`: **4 de 4 comprobaciones cumplidas** (contenedor `healthy`, usuario no root `uid=10001`, sin `GEMINI_API_KEY` embebida y `20/20` casos HTTP en verde).
- `verificar_stack.py`: **7 de 7 comprobaciones cumplidas** (`compose.yaml` válido, `docker compose up -d --build --wait`, `api` e `interfaz` en estado `healthy`, respuesta `/salud`, comunicación `interfaz -> api` en `/preguntar`, `20/20` casos HTTP y apagado limpio con `docker compose down`).
- `verificar_entrega.py`: **7 de 7 comprobaciones cumplidas** (composición con dos servicios, secciones de `README.md`, variables documentadas, archivos citados existentes, puertos `8000` y `8080`, registro de verificación cruzada con `VC-1` a `VC-6` en `PASA` y auditoría de secretos).
- `pytest -q`: **214 pruebas aprobadas** (incluyendo suite de Gate 2, pruebas HTTP de API, interfaz web y pruebas parciales aisladas).

## Evidencia de contenedores en ejecución

Captura de Docker Desktop mostrando el stack `modellab-ai` activo con los contenedores `api-1` (`8000:8000`) e `interfaz-1` (`8080:8000`) en ejecución:

![Contenedores Docker Compose en ejecución](docker_contenedores_funcionando.jpg)

[Verificación cruzada](verificacion_cruzada.md) · [Práctica del bloque 37](https://learning-pro.skillnest.com/mod/page/view.php?id=23490) · [Actividad core del bloque 38](https://learning-pro.skillnest.com/mod/page/view.php?id=23493)
