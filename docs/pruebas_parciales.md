# Plan de pruebas parciales por componente

| Componente | Entrada | Salida | Doble | Archivo | Defecto introducido | Detectado |
|---|---|---|---|---|---|---|
| recuperar | pregunta (texto) | lista de {fuente, texto} | corpus de dos secciones en memoria | tests/parciales/test_recuperar.py | clave "texto" renombrada a "contenido" en servicio/cadena.py | sí |
| construir_prompt | pregunta y lista de fragmentos | prompt (texto no vacío) | fragmentos escritos a mano | tests/parciales/test_prompt.py | omisión de {contexto} en el prompt | sí |
| generar | prompt y fragmentos | respuesta (texto no vacío) | ModeloSimulado y monkeypatch de entorno | tests/parciales/test_modelo.py | retorno de cadena vacía en ModeloSimulado.generar | sí |
| empaquetar | texto y lista de fragmentos | tupla (respuesta, fuentes únicas) | fragmentos repetidos en memoria | tests/parciales/test_empaquetar.py | eliminación del filtro de deduplicación de fuentes | sí |
| config | variables de entorno | entorno, booleano y clave | monkeypatch (sin leer entorno real) | tests/parciales/test_config.py | omisión de validación cuando falta GEMINI_API_KEY | sí |
| perfilador | bytes CSV, nombre y objetivo | diccionario de perfil determinista | CSV sintético en memoria | tests/parciales/test_perfilador.py | omisión de validación de extensión .csv | sí |
