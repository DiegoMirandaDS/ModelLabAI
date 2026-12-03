# Diario de fricción en la transferencia de ModelLab AI

| ID | Sección del README | Fricción observada | Solución aplicada en README.md |
|---|---|---|---|
| FR-01 | Requisitos | No indicaba explícitamente Python 3.12 coincidente con `Dockerfile`. | Se fijó Python 3.12 en `Requisitos` igual que `FROM python:3.12-slim`. |
| FR-02 | Instalación | Faltaban los comandos de instalación en orden con `requirements-dev.txt`. | Se agregó la sección `Instalación` con venv y `pip install -r requirements-dev.txt`. |
| FR-03 | Configuración | `PERMITIR_RESPALDO` y `API_TRAZAS_PATH` se leían en el código sin figurar en `.env.example`. | Se declararon las 7 variables en `.env.example` y en `Configuración` con etiqueta `(secreto)` o `(configuración)`. |
| FR-04 | Cómo arrancar | No quedaba claro cómo levantar API e interfaz sin Docker en desarrollo local. | Se documentó arranque con `docker compose up -d --build` y con `uvicorn` en `:8000` y `:8080`. |
| FR-05 | Cómo comprobar | No explicaba qué esperar cuando `clave_modelo` dice `sin clave`. | Se aclaró en `Cómo comprobar que funciona` y en `Problemas frecuentes`. |
| FR-06 | Pruebas | No había una sección dedicada a la suite y a los verificadores del Módulo 3. | Se añadió `Pruebas` con `python -m pytest -q` y los scripts `verificar_*.py`. |
| FR-07 | Decisiones | Faltaba el resumen de decisiones de arquitectura (`D-01` a `D-06`). | Se añadió `Decisiones técnicas` enlazando `docs/decisiones.md`. |
| FR-08 | Limitaciones | Las limitaciones conocidas estaban repartidas en varios reportes. | Se añadió `Limitaciones conocidas` enlazando `docs/limitaciones.md`. |
| FR-09 | Estructura | Los múltiples archivos de la raíz dificultaban orientarse en un clon limpio. | Se añadió `Estructura del repositorio` explicando cada carpeta y prefijo. |
| FR-10 | Problemas frecuentes | No se documentaba el error de Docker Desktop detenido ni el puerto ocupado. | Se añadieron síntomas y soluciones concretas en `Problemas frecuentes`. |
