# Verificación cruzada del despliegue
Revisor: Diego Miranda (autorrevisión)
Repositorio revisado: ModelLabAI (rama main)
Fecha: 2026-12-03
Se siguió únicamente: README.md

## Resultado por criterio
- VC-1 (clon limpio): PASA - `git status --short` confirma todos los archivos requeridos de `servicio/`, `interfaz/`, `Dockerfile`, `interfaz/Dockerfile`, `.dockerignore`, `interfaz/.dockerignore`, `compose.yaml` y `requirements-dev.txt` listos para versionar, y ambos Dockerfiles cumplen 7/7 en `python verificar_dockerfile.py`.
- VC-2 (configuración documentada): PASA - `.env.example` declara `GEMINI_API_KEY` vacía más `MODELO`, `ENTORNO`, `GEMINI_MODEL` y `GEMINI_EMBEDDING_MODEL`, todas explicadas en la sección `Configuración` de `README.md`.
- VC-3 (arranque con un comando): FALLA - `docker info` devolvió `failed to connect to the docker API at npipe:////./pipe/dockerDesktopLinuxEngine` porque Docker Desktop no estaba iniciado en el host Windows durante esta comprobación.
- VC-4 (servicios sanos y alcanzables): FALLA - pendiente de validar en contenedores una vez iniciado Docker Desktop; en ejecución local sin contenedores, `tests/test_interfaz.py` y `tests/test_api.py` verificaron `/salud`, `/api/perfilar`, `/api/recomendar`, `/preguntar` y respuesta `502` ante API caída.
- VC-5 (comportamiento verificable): FALLA - `python verificar_stack.py` no pudo levantarse sin el demonio Docker activo; contra Uvicorn local en `:8000`, `cliente_externo.py` y `registrar_pruebas.py` pasaron 20/20 casos.
- VC-6 (sin secretos y apagado limpio): PASA - `python buscar_secretos.py` cumplió 5/5 (sin secretos en archivos, `.env` ignorado y no versionado, `.env.example` limpio); la auditoría de imagen (`SEC-5` con etiqueta) queda lista para ejecutarse al construir las imágenes.

## Hallazgos
- Hallazgo 1 (VC-2): `.env.example` contenía el texto de relleno `GEMINI_API_KEY=tu_clave_aqui`, lo que provoca fallo en `SEC-4` de `buscar_secretos.py`.
  Decisión: aceptado - se dejó `GEMINI_API_KEY=` vacía y se agregaron `MODELO=simulado` y `ENTORNO=desarrollo` con comentarios en `.env.example` y `README.md`.
- Hallazgo 2 (VC-3): el motor de Docker Desktop no estaba activo en Windows ni habilitada la integración WSL2 en Ubuntu-24.04, impidiendo ejecutar `docker compose up -d --build`.
  Decisión: aplazado - iniciar Docker Desktop con integración WSL2 y ejecutar `docker compose up -d --build`, `python buscar_secretos.py modellab-ai/api:0.3` y `python verificar_stack.py` para revalidar VC-3, VC-4 y VC-5.
- Hallazgo 3 (VC-4): `VC-4` no pudo comprobarse dentro de la red puente de Compose mientras Docker Desktop estuvo detenido.
  Decisión: aplazado - se revalidará junto con VC-3 al levantar `compose.yaml` y verificar `docker compose ps` (`healthy`) en los puertos `8000` y `8080`.
- Hallazgo 4 (VC-5): `verificar_stack.py` requiere contenedores activos para validar los 20 casos sobre la pila contenerizada.
  Decisión: aplazado - se ejecutará `python verificar_stack.py` tras activar Docker Desktop y se actualizará este registro con los resultados reales.
