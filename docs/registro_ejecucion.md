<!-- AUTO:INICIO -->
# Registro de ejecución completa

| Campo | Valor |
|---|---|
| Fecha (UTC) | 2026-12-11 01:40:38 |
| Commit del código | d102f2e (sin cambios) |
| Destino probado | interfaz (http://127.0.0.1:8080) -> api (http://127.0.0.1:8000) |
| Salud interfaz | ok |

## Componentes ejecutados

| Componente | Modo | Detalle |
|---|---|---|
| Perfilador Python (`src/perfilador_generico.py`) | real | Perfilado determinista local |
| Corpus técnico (`docs/rag/`) | real | Recuperación léxica sobre secciones Markdown |
| Modelo (`servicio/modelo.py`) | simulado | clave_modelo=configurado |
| Servicio FastAPI (`servicio/main.py`) | real | HTTP en puerto 8000 |
| Interfaz web (`interfaz/main.py`) | real | HTTP en puerto 8080 |

Escenarios: 12 de 12 cumplidos
Pruebas automáticas: 240 pasan, 0 fallan

| Escenario | Categoría | Resultado |
|---|---|---|
| E-01 | frecuente | pasa |
| E-02 | frecuente | pasa |
| E-03 | frecuente | pasa |
| E-04 | frecuente | pasa |
| E-05 | variante | pasa |
| E-06 | variante | pasa |
| E-07 | variante | pasa |
| E-08 | fuera de alcance | pasa |
| E-09 | fuera de alcance | pasa |
| E-10 | error esperado | pasa |
| E-11 | error esperado | pasa |
| E-12 | control | pasa |

<!-- AUTO:FIN -->
## Qué se observó

Los 12 escenarios end-to-end (5 categorías) pasaron sobre la pila contenerizada en Docker Compose (`interfaz` en `:8080` hacia `api` en `:8000`, ambos en estado `healthy`) atravesando la cadena completa de recuperación, fundamentación (`servicio/fundamentacion.py`) y filtro de seguridad (`servicio/seguridad.py`), con resultados idénticos en dos corridas consecutivas y 238 pruebas automáticas en verde. Las variantes con sinónimos (`nulos`/`faltantes`, `repetidas`/`duplicados`, `leakage`/`fuga`) recuperaron las secciones esperadas de `docs/rag/` y las preguntas fuera de alcance devolvieron abstención con `fuentes: []`.

## Qué no se probó

No se ejecutó la generación remota contra Gemini (`MODELO=real`), ya que la corrida operó con `ModeloSimulado` (`MODELO=simulado`) para mantener repetibilidad sin consumo de cuota externa. Tampoco se evaluó concurrencia con múltiples usuarios simultáneos ni carga sostenida sobre archivos CSV cercanos al límite de 5 MB.

## Siguiente paso

Validar la cadena completa en `MODELO=real` con cuota controlada de Gemini y ejecutar una prueba de carga básica con archivos CSV cercanos al límite de 5 MB antes de una eventual puesta en producción.
