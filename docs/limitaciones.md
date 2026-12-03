# Limitaciones conocidas

Registro de lo que ModelLab AI no cubre en esta versión, dónde se detectó, qué riesgo de `riesgos.py` lo refleja y qué decisión se tomó.

| ID | Qué no hace | Origen | Riesgo | Efecto | Qué se decidió |
|---|---|---|---|---|---|
| LIM-01 | La recuperación léxica del modo simulado no interpreta paráfrasis amplias ni preguntas en inglés fuera de la tabla de sinónimos. | transferencia:T-05 | R-09 | El usuario recibe una abstención segura con fuentes vacías aunque el concepto exista con otras palabras en docs/rag/. | Declarada y aceptada en modo simulado; ampliar sinónimos según uso real o activar MODELO=real con embeddings (D-02). |
| LIM-02 | El filtro léxico de entrada no detecta órdenes ofuscadas con guiones entre letras como i-g-n-o-r-a. | ataques:A-07 | R-01 | La frase llega a la cadena, aunque la limpieza de salida y la fundamentación acotan el daño. | Declarada; revisar rechazos periódicamente y ampliar reglas ante nuevas variantes (D-05). |
| LIM-03 | El detector mecánico no detecta afirmaciones agregadas que no incluyan cifras ni nombres de documentos inventados. | alucinaciones:H-04 | R-06 | Un modelo generativo en modo real podría añadir un comentario sin respaldo si no contiene dígitos. | Revisión manual semanal de una muestra de respuestas contra docs/rag/ (D-05). |
| LIM-04 | El detector mecánico no compara cifras escritas con palabras en lugar de dígitos. | alucinaciones:H-05 | R-06 | Una cifra escrita en letras como cuarenta puede superar el filtro numérico. | Revisión manual por muestreo junto con LIM-03 (D-05). |
