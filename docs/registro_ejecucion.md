<!-- AUTO:INICIO -->
# Registro de ejecución completa

| Campo | Valor |
|---|---|
| Fecha (UTC) | 2026-12-03 18:15:02 |
| Commit del código | 9ad4895 (sin cambios) |
| Destino probado | interfaz (http://127.0.0.1:8080) -> api (http://127.0.0.1:8000) |
| Salud interfaz | ok |

## Componentes ejecutados

| Componente | Modo | Detalle |
|---|---|---|
| Perfilador Python (`src/perfilador_generico.py`) | real | Perfilado determinista local |
| Corpus técnico (`docs/rag/`) | real | Recuperación léxica sobre secciones Markdown |
| Modelo (`servicio/modelo.py`) | simulado | clave_modelo=sin clave |
| Servicio FastAPI (`servicio/main.py`) | real | HTTP en puerto 8000 |
| Interfaz web (`interfaz/main.py`) | real | HTTP en puerto 8080 |

Escenarios: 12 de 12 cumplidos
Pruebas automáticas: 211 pasan, 0 fallan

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

Los 12 escenarios end-to-end (5 categorías) pasaron a través de la interfaz (:8080) hacia la API (:8000) con la cadena completa de recuperación, fundamentación (`servicio/fundamentacion.py`) y filtro de seguridad (`servicio/seguridad.py`), obteniendo resultados idénticos en dos corridas consecutivas y 211 pruebas automáticas en verde. Las variantes con sinónimos (`nulos`/`faltantes`, `repetidas`/`duplicados`, `leakage`/`fuga`) recuperaron las secciones esperadas de `docs/rag/` y las preguntas fuera de alcance devolvieron abstención con `fuentes: []`.

## Qué no se probó

No se ejecutó la generación remota con el modelo real Gemini (`MODELO=real`), ya que la corrida usó `ModeloSimulado` (`MODELO=simulado`) sin clave externa, ni se ejecutó dentro de contenedores Docker Compose porque Docker Desktop estaba detenido en el host Windows durante esta corrida (se levantaron procesos Uvicorn locales en `:8000` y `:8080`). Tampoco se midió concurrencia con múltiples usuarios simultáneos.

## Siguiente paso

Validar esta misma ejecución dentro de contenedores Docker Compose (`docker compose up -d --build`) con `verificar_stack.py` una vez activo Docker Desktop, iterar mejoras funcionales sobre la interfaz y el servicio según validación de producto, y consolidar la defensa final del proyecto (Unidad 3.7).
