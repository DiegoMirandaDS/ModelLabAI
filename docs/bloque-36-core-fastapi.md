# Bloques 35–36 · Servicio FastAPI, validación de entradas y pruebas HTTP

## Estructura del servicio

El servicio expone la funcionalidad de **ModelLab AI** en `servicio/` con separación en tres capas, sin alterar los módulos ni la suite del Gate 2:

| Archivo | Responsabilidad |
|---|---|
| `src/perfilador_generico.py` | Perfilado determinista de cualquier CSV válido (dimensiones, tipos lógicos, nulos, duplicados y balance del objetivo) y reutilización de `iranian_churn`. |
| `servicio/esquemas.py` | Contratos Pydantic v2 con descripciones, ejemplos y reglas de validación (`min_length`, `max_length`, patrones y recorte de espacios). |
| `servicio/errores.py` | Formato uniforme de error JSON (`codigo`, `mensaje` y `campos` en `422`), sin repetir el valor recibido ni exponer trazas internas en `500`. |
| `servicio/logica.py` | Recuperación sobre el corpus técnico `docs/rag/`, generación de plan ETL y estrategia de modelado, modo `MODELO=simulado` por defecto, `503` explícito en `MODELO=real` sin `GEMINI_API_KEY` y trazas por metadatos sin PII. |
| `servicio/main.py` | Capa HTTP en FastAPI con endpoints tipados y respuestas de error documentadas en OpenAPI (`/docs`). |

## Endpoints expuestos

| Método y ruta | Función | Respuestas documentadas |
|---|---|---|
| `GET /salud` | Estado del servicio, modo activo (`simulado`/`real`) y catálogo disponible. | `200` |
| `GET /datasets/{dataset_id}` | Metadatos de un dataset del catálogo (patrón `^[a-z][a-z0-9_]{1,40}$`). | `200`, `404`, `422`, `500` |
| `POST /datasets/perfilar` | Perfilado determinista de un CSV subido (`multipart/form-data`) o de `iranian_churn`. | `200`, `404`, `422`, `500` |
| `POST /recomendar` | Diagnóstico, plan ETL por columna, estrategia de modelado, citas y `trace_id`. | `200`, `404`, `422`, `500`, `503` |
| `POST /consultas` | Consulta al corpus técnico `docs/rag/` con citas por sección o abstención (`fuentes: []`). | `200`, `422`, `500`, `503` |

## Verificación y pruebas HTTP

```bash
python verificar_fastapi.py
python verificar_servicio.py
python -m pytest -q
uvicorn servicio.main:app --host 127.0.0.1 --port 8000
python cliente_externo.py http://127.0.0.1:8000
python registrar_pruebas.py http://127.0.0.1:8000
```

Resultados verificados en modo `MODELO=simulado` (sin clave de API externa):

- `verificar_fastapi.py`: `Importaciones correctas` (`fastapi`, `uvicorn`, `pydantic`, `httpx2`).
- `verificar_servicio.py`: **8 de 8 comprobaciones cumplidas** (`DOC-1`, `DOC-2`, `CA-01` a `CA-06`).
- `tests/test_api.py` + suite completa: **144 pruebas aprobadas** (`120` heredadas de Gate 2 + `24` de la API, incluidos flujo CSV genérico → recomendación, `503` sin clave en `MODELO=real`, `500` sin fuga de detalles internos y privacidad de trazas).
- `cliente_externo.py` y `registrar_pruebas.py` contra Uvicorn en `http://127.0.0.1:8000`: **20 de 20 casos cumplidos** (`7` válidos `V-01`–`V-07` y `13` inválidos `I-01`–`I-13` cubriendo `404`, `405` y `422`).
- Comprobación negativa de validación: al retirar temporalmente `min_length=3` y la validación de longitud en `Consulta.pregunta` durante el ensayo de control, los casos `I-02` e `I-03` fallaron con `200` en lugar de `422`; al restaurar la restricción, toda la tabla volvió a `20/20` en `PASA`.

[Registro de pruebas HTTP](registro_pruebas.md) · [Ficha de diseño funcional](ficha_diseno_funcional.md) · [Práctica del bloque 35](https://learning-pro.skillnest.com/mod/page/view.php?id=23484) · [Actividad core del bloque 36](https://learning-pro.skillnest.com/mod/page/view.php?id=23487)
