# Bloques 33–34 · Diseño funcional, criterios de aceptación y plan por hitos

## Alcance funcional

La [ficha de diseño funcional](ficha_diseno_funcional.md) define el paso de **ModelLab AI** desde scripts CLI hacia una aplicación web modular con dos contenedores: un servicio HTTP en FastAPI (`:8000`) y una interfaz web (`:8080`).

El flujo separa responsabilidades deterministas y generativas:

1. **Perfilado determinista en Python:** carga un archivo CSV (o el dataset público `iranian_churn`) y calcula dimensiones, tipos, nulos, duplicados y balance del objetivo sin llamadas al LLM.
2. **Recomendación y consultas RAG:** interpreta el perfil junto al corpus técnico en `docs/rag/` indexado en Chroma para proponer un plan de ETL por columna, estrategia de validación/algoritmos candidatos y respuestas con citas verificables (o abstención explícita si el corpus no cubre la consulta).
3. **Modo simulado por defecto y modo real opcional:** el servicio arranca sin clave externa (`MODELO=simulado`) y responde HTTP `503` si se activa `MODELO=real` sin `GEMINI_API_KEY`.

## Presupuesto y priorización

El presupuesto se calcula sobre `20 h` disponibles, reservando `30 %` (`6,0 h`) para pruebas, documentación y defensa, y `20 %` (`4,0 h`) para imprevistos (`10,0 h` netas de construcción):

| Cajón | Requerimientos | Criterio |
|---|---|---|
| Imprescindible (MVP) | `RF-01`, `RF-02`, `RF-03`, `RF-05` | Cubre las tres capas obligatorias (`api`, `rag`, `contenedor`) en `9,0 h` reales estimadas. |
| Deseable | `RF-04` | Previsualización y aplicación web del ETL con descarga; se mantiene en CLI desde el Gate 2 y entra en web solo si sobra margen. |
| Fuera de alcance | `RF-06`, `RF-07` | Entrenamiento productivo/MLOps y conexión a bases corporativas con datos reales. |

## Arquitectura, revisión y verificación

El [diagrama de arquitectura del Módulo 3](diagrama_arquitectura_m3.png) (fuente editable [`diagrama_arquitectura_m3.dot`](diagrama_arquitectura_m3.dot)) alinea los nombres de sus componentes con la sección 3 de la ficha y conserva intacto el diagrama histórico del ADR-001. La [revisión del alcance](revision_alcance.md) registra tres hallazgos (dos aceptados y aplicados sobre el alcance y los casos negativos `CA-02`/`CA-06`, y uno rechazado con motivo).

```bash
python presupuesto_alcance.py
python verificar_ficha.py
python resumen_ficha.py
python verificar_ficha_completa.py
```

Resultados comprobados:

- `presupuesto_alcance.py`: `DENTRO DEL MVP (9.0 h)` de `10.0 h` netas; las tres capas obligatorias (`api`, `rag`, `contenedor`) cubiertas.
- `verificar_ficha.py`: `Ficha verificada: secciones 1 a 3 completas` (0 errores, 0 avisos).
- `resumen_ficha.py`: `7` RF, `3` RNF, `10` criterios de aceptación (`CA-01` a `CA-10`), `5` hitos (`16.0 h de 16.0 h posibles`), `0` requerimientos o criterios huérfanos.
- `verificar_ficha_completa.py`: `Ficha verificada: las cinco secciones son coherentes` (0 errores, 0 avisos).

[Ficha de diseño funcional](ficha_diseno_funcional.md) · [Revisión del alcance](revision_alcance.md) · [Práctica del bloque 33](https://learning-pro.skillnest.com/mod/page/view.php?id=23478) · [Actividad core del bloque 34](https://learning-pro.skillnest.com/mod/page/view.php?id=23481)
