# Bloques 39–41 · Integración modular, pruebas parciales y registro E2E

## Separación de la cadena y guardias de contrato (Bloque 39)

La consulta RAG se descompuso en módulos independientes sin dependencias HTTP ni lectura de entorno al importar:

- `servicio/contratos.py`: valida los contratos de salida entre etapas (`verificar_fragmentos`, `verificar_prompt`, `verificar_texto_generado`, `verificar_empaquetado`).
- `servicio/cadena.py`: implementa `recuperar`, `construir_prompt`, `generar`, `empaquetar` y `ejecutar_cadena` con normalización de sinónimos técnicos sobre `docs/rag/`.
- `servicio/modelo.py` y `servicio/respaldo.py`: separan `ModeloSimulado`, `ModeloRespaldo` (solo cuando `PERMITIR_RESPALDO=1`) y la llamada real a Gemini con rechazo HTTP `503` si falta `GEMINI_API_KEY`.

El plan [`docs/pruebas_parciales.md`](pruebas_parciales.md) cubre seis componentes aislados en `tests/parciales/` (`test_recuperar.py`, `test_prompt.py`, `test_modelo.py`, `test_empaquetar.py`, `test_config.py`, `test_perfilador.py`), acompañados por `test_contratos.py`, `test_cadena.py` y `test_respaldo.py`. Cada componente fue probado inyectando un defecto real sobre copia temporal con `verificar_defectos.py` (6/6 detectados).

## Ejecución end-to-end y bitácora (Bloque 40)

[`escenarios.py`](../escenarios.py) define **12 escenarios (`E-01` a `E-12`)** en **5 categorías** (`frecuente`, `variante`, `fuera de alcance`, `error esperado` y `control`). [`ejecutar_escenarios.py`](../ejecutar_escenarios.py) los ejecuta a través de la interfaz (`:8080/preguntar` → `:8000/consultas`) y verifica repetibilidad en dos corridas consecutivas. [`docs/bitacora_ajustes.md`](bitacora_ajustes.md) registra las iteraciones de ajuste (una mejora conservada y una variación descartada).

## Registro de ejecución completa (Bloque 41)

[`registrar_ejecucion.py`](../registrar_ejecucion.py) escribe la zona automática de [`docs/registro_ejecucion.md`](registro_ejecucion.md) asociada al commit limpio del código y conserva las tres secciones manuales (*Qué se observó*, *Qué no se probó* y *Siguiente paso*). Los componentes de respaldo quedan declarados en [`docs/respaldos.md`](respaldos.md).

```bash
python verificar_parciales.py
python ejecutar_escenarios.py --dos-veces
python verificar_ejecucion.py
python registrar_ejecucion.py
python verificar_registro.py
```

[Plan de pruebas parciales](pruebas_parciales.md) · [Bitácora de ajustes](bitacora_ajustes.md) · [Respaldos](respaldos.md) · [Registro de ejecución](registro_ejecucion.md) · [Bloque 39](https://learning-pro.skillnest.com/mod/page/view.php?id=23496) · [Bloque 40](https://learning-pro.skillnest.com/mod/page/view.php?id=23499) · [Bloque 41](https://learning-pro.skillnest.com/mod/page/view.php?id=23502)
