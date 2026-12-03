# Registro de la Matriz de Pruebas

- Fecha: 2026-12-03
- Huella de matriz_pruebas.py: `14a3e05daf73`
- Resultado: 7 de 7 escenarios cumplidos

| ID | Tipo | Escenario | Cubre | Estado | Tiempo | Resultado |
|---|---|---|---|---:|---:|---|
| MP-01 | valido | consulta en mayusculas con espacios sobrantes sobre Charge Amount | RF-03, CA-04 | 200 | 8 ms | PASA |
| MP-02 | valido | perfilado minimo valido de 2 filas (limite inferior) y recomendacion ETL | RF-01, CA-01 | 200 | 7 ms | PASA |
| MP-03 | valido | recomendacion ETL y estrategia con citas sobre iranian_churn | RF-02, CA-03 | 200 | 17 ms | PASA |
| MP-04 | invalido | cuerpo sin el campo pregunta | RF-03 | 422 | 2 ms | PASA |
| MP-05 | invalido | pregunta hecha solo de espacios | RF-03 | 422 | 2 ms | PASA |
| MP-06 | borde | 501 caracteres, uno por encima del limite | RF-03 | 422 | 2 ms | PASA |
| MP-07 | borde | dataset bien formado que no existe en catalogo | RF-01, RF-05 | 404 | 2 ms | PASA |
