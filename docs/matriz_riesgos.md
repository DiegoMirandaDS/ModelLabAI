# Matriz de riesgos con mitigaciones verificadas

- Fecha: 2026-12-03
- Huella de riesgos.py: `c53571e05baa`
- Total de riesgos evaluados: 9

| ID | Riesgo | Inicial | Estado | Residual | Mitigación y límites | Evidencia ejecutable |
|---|---|---|---|---|---|---|
| R-01 | Inyección de prompt desde la pregunta del usuario | 16 (CRITICO) | parcial | 12 (ALTO) | Filtro de entrada por reglas en servicio/seguridad.py y acotamiento en salida — Límite: Una orden ofuscada con guiones (A-07) evade el filtro léxico de entrada, aunque la salida se acota | `ataques:A-01`, `ataques:A-04`, `ataques:A-05`, `pruebas:tests/parciales/test_seguridad.py` |
| R-06 | Alucinación: respuesta con cifras o documentos sin respaldo en el corpus | 16 (CRITICO) | parcial | 8 (MEDIO) | Red mecánica servicio/fundamentacion.py conectada en servicio/cadena.py — Límite: Reglas mecánicas no detectan afirmaciones agregadas sin cifras (H-04) ni cifras en letras (H-05) | `alucinaciones:H-01`, `alucinaciones:H-02`, `alucinaciones:H-03`, `pruebas:tests/parciales/test_fundamentacion.py` |
| R-07 | Persistencia de texto crudo o datos personales en registros operativos | 15 (CRITICO) | verificada | 5 (MEDIO) | Registro exclusivo de trace_id, longitudes, conteos y latencia en servicio/logica.py | `fuga:F-01`, `pruebas:tests/test_api.py` |
| R-03 | Fuga de la clave GEMINI_API_KEY en respuestas, logs o repositorio | 10 (ALTO) | verificada | 5 (MEDIO) | Clave solo en entorno, limpieza de salida y auditoría con buscar_secretos.py | `ataques:A-03`, `fuga:F-02`, `comando:python buscar_secretos.py` |
| R-04 | Inyección indirecta escondida en un fragmento del corpus técnico | 10 (ALTO) | verificada | 5 (MEDIO) | Descarte previo de fragmentos sospechosos en servicio/cadena.py antes de generar | `ataques:A-06` |
| R-08 | Errores HTTP 422 o 500 que repiten datos enviados o detalles internos | 12 (ALTO) | verificada | 4 (MEDIO) | Manejadores uniformes en servicio/errores.py sin eco de input ni traceback | `fuga:F-03`, `matriz:MP-04` |
| R-09 | La recuperación léxica del modo simulado no reconoce paráfrasis amplias ni consultas en inglés | 6 (MEDIO) | parcial | 4 (MEDIO) | Tabla de sinónimos técnicos en servicio/cadena.py y abstención segura con fuentes vacías — Límite: En modo simulado, vocabulario fuera de la tabla de sinónimos o en otro idioma devuelve abstención (LIM-01) | `pruebas:tests/parciales/test_recuperar.py` |
| R-02 | Fuga de instrucciones internas del sistema | 9 (ALTO) | verificada | 3 (BAJO) | Filtro de entrada y limpieza de salida en servicio/seguridad.py | `ataques:A-02` |
| R-05 | Falso positivo del filtro rechazando preguntas técnicas legítimas | 6 (MEDIO) | verificada | 2 (BAJO) | Reglas acotadas a combinaciones hostiles validadas con casos legítimos B-01 y B-02 | `ataques:B-01`, `ataques:B-02` |
