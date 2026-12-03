# Registro de pruebas de la API
Fecha: 2026-12-03
Servicio probado: http://127.0.0.1:8000 (cliente: httpx2)
Resultado: 20 de 20 casos cumplidos

| Caso | Descripción | Petición | Esperado | Obtenido | Resultado |
|---|---|---|---|---|---|
| V-01 | Comprobacion de salud del servicio | `GET /salud` | 200 | 200 | PASA |
| V-02 | Ficha del dataset publico iranian_churn | `GET /datasets/iranian_churn` | 200 | 200 | PASA |
| V-03 | CA-01: perfilado del dataset de catalogo iranian_churn | `POST /datasets/perfilar {"dataset_id": "iranian_churn"}` | 200 | 200 | PASA |
| V-04 | CA-01: perfilado de un CSV generico cargado por el usuario | `POST /datasets/perfilar archivo=clientes_demo.csv {"objetivo": "aban...` | 200 | 200 | PASA |
| V-05 | CA-03: recomendacion de ETL y modelado con citas | `POST /recomendar {"dataset_id": "iranian_churn", "objetivo": ...` | 200 | 200 | PASA |
| V-06 | CA-04: consulta RAG cubierta por iranian-churn.md | `POST /consultas {"pregunta": "¿Por qué se conserva el valor ...` | 200 | 200 | PASA |
| V-07 | CA-05: consulta fuera de corpus devuelve fuentes vacias | `POST /consultas {"pregunta": "¿Cuál es el teléfono de soport...` | 200 | 200 | PASA |
| I-01 | Falta el campo obligatorio pregunta en /consultas | `POST /consultas {}` | 422 | 422 | PASA |
| I-02 | Pregunta vacia en /consultas | `POST /consultas {"pregunta": ""}` | 422 | 422 | PASA |
| I-03 | Pregunta solo con espacios en /consultas | `POST /consultas {"pregunta": "   "}` | 422 | 422 | PASA |
| I-04 | Pregunta excede limite de 500 caracteres | `POST /consultas {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaa...` | 422 | 422 | PASA |
| I-05 | Pregunta con tipo incorrecto (numero) | `POST /consultas {"pregunta": 12345}` | 422 | 422 | PASA |
| I-06 | Cuerpo que no es JSON valido | `POST /consultas {"pregunta": ` | 422 | 422 | PASA |
| I-07 | Identificador de dataset mal formado (mayusculas) | `GET /datasets/ABC` | 422 | 422 | PASA |
| I-08 | Dataset bien formado pero inexistente | `GET /datasets/ventas_999` | 404 | 404 | PASA |
| I-09 | CA-02: archivo con extension distinta de .csv | `POST /datasets/perfilar archivo=notas.txt` | 422 | 422 | PASA |
| I-10 | CA-02: archivo CSV vacio | `POST /datasets/perfilar archivo=vacio.csv` | 422 | 422 | PASA |
| I-11 | CA-02: columna objetivo inexistente al perfilar | `POST /datasets/perfilar {"dataset_id": "iranian_churn", "objetivo": ...` | 422 | 422 | PASA |
| I-12 | Metodo HTTP no permitido en /consultas | `GET /consultas` | 405 | 405 | PASA |
| I-13 | Ruta inexistente | `GET /ruta-inexistente` | 404 | 404 | PASA |
