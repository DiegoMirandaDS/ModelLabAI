# Verificación cruzada del despliegue
Revisor: Diego Miranda (autorrevisión)
Repositorio revisado: ModelLabAI (rama main)
Fecha: 2026-12-04
Se siguió únicamente: README.md

## Resultado por criterio
- VC-1 (clon limpio): PASA - `Dockerfile`, `interfaz/Dockerfile`, `.dockerignore`, `interfaz/.dockerignore`, `compose.yaml`, `requirements.txt` y `requirements-dev.txt` están presentes y ambos Dockerfiles cumplen 7/7 en `python verificar_dockerfile.py`.
- VC-2 (configuración documentada): PASA - `.env.example` declara `GEMINI_API_KEY` vacía junto con `MODELO`, `PERMITIR_RESPALDO`, `ENTORNO`, `GEMINI_MODEL`, `GEMINI_EMBEDDING_MODEL` y `API_TRAZAS_PATH`, todas documentadas en `Configuración` de `README.md`.
- VC-3 (arranque con un comando): PASA - `docker compose up -d --build --wait` construyó `modellab-ai/api:0.3` y `modellab-ai/interfaz:0.3` y levantó la pila sin errores (Docker Engine 29.6.2, Docker Compose v5.3.1).
- VC-4 (servicios sanos y alcanzables): PASA - `docker compose ps` mostró `api` (`:8000`) e `interfaz` (`:8080`) en estado `healthy`, ejecutando ambos como usuario sin privilegios (`uid=10001`), y la interfaz respondió `/preguntar` consultando a la API por la red puente de Compose.
- VC-5 (comportamiento verificable): PASA - `python verificar_imagen.py modellab-ai/api:0.3` cumplió 4/4, `python verificar_stack.py` cumplió 7/7 (incluyendo 20/20 casos HTTP contra la API en contenedor) y `python ejecutar_escenarios.py --dos-veces` pasó 12/12 con repetibilidad confirmada a través de los contenedores.
- VC-6 (sin secretos y apagado limpio): PASA - `python buscar_secretos.py modellab-ai/api:0.3` y `python buscar_secretos.py modellab-ai/interfaz:0.3` cumplieron 5/5 (sin secretos en archivos ni en capas/entorno de imagen), y `docker compose down` (`STK-7`) detuvo y eliminó todos los contenedores del proyecto sin dejar restos.

## Hallazgos
- Hallazgo 1 (VC-2): `.env.example` contenía inicialmente el texto de relleno `GEMINI_API_KEY=tu_clave_aqui`, lo que provoca fallo en `SEC-4` de `buscar_secretos.py`.
  Decisión: aceptado - se dejó `GEMINI_API_KEY=` vacía y se documentaron las variables de configuración con sus valores por defecto en `.env.example` y `README.md`.
- Hallazgo 2 (VC-3): en una primera comprobación Docker Desktop estaba detenido en Windows, impidiendo ejecutar `docker compose up -d --build`.
  Decisión: aceptado - se inició Docker Desktop y se verificó la construcción y arranque completo con `docker compose up -d --build --wait` (`STK-1` y `STK-2` en `PASA`).
- Hallazgo 3 (VC-4): `compose.yaml` no reenviaba `PERMITIR_RESPALDO` ni `API_TRAZAS_PATH`, pese a figurar en `.env.example` y `README.md`.
  Decisión: aceptado - se añadieron ambas variables con sus valores por defecto en `compose.yaml` y se validó el estado `healthy` de `api` e `interfaz` (`STK-3`, `STK-4` y `STK-5` en `PASA`).
- Hallazgo 4 (VC-5): faltaba validar las imágenes construidas (`verificar_imagen.py`, `buscar_secretos.py` con etiqueta de imagen y `verificar_stack.py`) contra el motor real de Docker.
  Decisión: aceptado - se ejecutaron las tres comprobaciones con resultados en verde (`4/4`, `5/5` en ambas imágenes y `7/7` en el stack completo).
