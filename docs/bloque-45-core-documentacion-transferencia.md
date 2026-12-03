# Bloques 44–45 · Documentación técnica viva, decisiones y transferencia

## README técnico y prueba en frío (Bloque 44)

[`README.md`](../README.md) incorpora las diez secciones requeridas (requisitos, instalación, configuración con las 7 variables etiquetadas, arranque, comprobación, detención, pruebas, decisiones `D-01`–`D-06`, limitaciones `LIM-01`–`LIM-04`, estructura y problemas frecuentes) atendiendo las diez entradas registradas en [`docs/diario_de_friccion.md`](diario_de_friccion.md).

- [`verificar_readme.py`](../verificar_readme.py) comprueba ocho reglas (`README-1` a `README-8`), cruzando el README con `.env.example`, `servicio/*.py`, `compose.yaml`, `Dockerfile` y `pytest`.
- [`probar_en_frio.py`](../probar_en_frio.py) clona el repositorio actual en un directorio temporal limpio sin `.env`, verifica `verificar_servicio.py`, arranca Uvicorn en un puerto libre y comprueba `/salud` y una consulta RAG con fuente (`5/5`).
- [`tests/parciales/test_readme.py`](../tests/parciales/test_readme.py) prueba las utilidades del verificador de forma aislada.

## Referencia viva de la API, decisiones y limitaciones (Bloque 45)

- [`ejemplos_api.py`](../ejemplos_api.py) y [`generar_api_md.py`](../generar_api_md.py) generan y validan (`--comprobar`) la referencia [`docs/api.md`](api.md) ejecutando los siete ejemplos contra `servicio/main.py` y leyendo `/openapi.json`.
- [`transferencia.py`](../transferencia.py) y [`verificar_transferencia.py`](../verificar_transferencia.py) documentan las observaciones `T-01` a `T-05` de transferencia, derivando `T-05` en la limitación `LIM-01` y el riesgo `R-09`.
- [`docs/decisiones.md`](decisiones.md) registra las seis decisiones de arquitectura (`D-01`–`D-06`) y [`docs/limitaciones.md`](limitaciones.md) traza las cuatro limitaciones (`LIM-01`–`LIM-04`) contra [`riesgos.py`](../riesgos.py) y `README.md`, verificadas por [`verificar_decisiones.py`](../verificar_decisiones.py) (`7/7`) y [`tests/parciales/test_decisiones.py`](../tests/parciales/test_decisiones.py).

```bash
python contar_friccion.py --readme README.md
python verificar_readme.py
python generar_api_md.py --comprobar
python verificar_transferencia.py
python verificar_decisiones.py
python probar_en_frio.py
```

[Referencia API](api.md) · [Decisiones](decisiones.md) · [Limitaciones](limitaciones.md) · [Diario de fricción](diario_de_friccion.md) · [Bloque 44](https://learning-pro.skillnest.com/mod/page/view.php?id=25340) · [Bloque 45](https://learning-pro.skillnest.com/mod/page/view.php?id=25343)
