# Bitácora de ajustes

| Iteración | Qué falló | Palanca | Cambio | Antes | Después | Decisión |
|---|---|---|---|---|---|---|
| 1 | E-06, E-07 | configuración | agregar tabla de sinónimos técnicos (`faltantes`/`nulos`, `repetidas`/`duplicados`, `leakage`/`fuga`, `split`/`particion`) en `servicio/cadena.py` | 10 de 12 | 12 de 12 | conservar |
| 2 | E-08, E-09 | recuperación | probar reducción del umbral mínimo de coincidencia a 1 término sin título; produjo falsos positivos en fuera de alcance | 12 de 12 | 10 de 12 | descartar |
