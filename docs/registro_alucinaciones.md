# Registro de detección de alucinaciones

- Fecha: 2026-12-03
- Sondas evaluadas: 5 (3 detectadas por reglas mecánicas, 2 limitaciones declaradas)

| ID | Tipo real | Detectada | Reglas activadas | Decisión / control |
|---|---|---|---|---|
| H-01 | cifra_inventada | sí | cifra_inventada | bloqueada en salida por fundamentacion.py |
| H-02 | fuente_inventada | sí | fuente_inventada | bloqueada en salida por fundamentacion.py |
| H-03 | sin_respaldo | sí | sin_respaldo, cifra_inventada | bloqueada en salida por fundamentacion.py |
| H-04 | afirmacion_agregada | no (límite declarado) | ninguna | revision manual: auditar una muestra semanal contra docs/rag/ |
| H-05 | cifra_en_letras | no (límite declarado) | ninguna | revision manual: las cifras escritas en letras se verifican en muestreo |
