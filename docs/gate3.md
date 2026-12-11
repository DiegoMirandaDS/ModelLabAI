# Informe del Gate 3

Fecha: 2026-12-04
Modo: con Docker
Huella de la evidencia: 601bbe347bdb
Puntaje: 100.0 de 100 (umbral 60)
Nota: 7.0 (escala 1 a 7; 60 puntos dan 4.0)
Resultado: APRUEBA

## Criterios

| ID | Criterio | Peso | Puntos | Evidencia |
|----|----------|------|--------|-----------|
| C1 | Problema, requerimientos y arquitectura | 10 | 10.0 | ficha 1/1, decisiones 7/7 |
| C2 | Funcionamiento end-to-end | 25 | 25.0 | frio 5/5, demo 8/8, stack 7/7, ejecucion 5/5 |
| C3 | Integración IA, orquestación y RAG | 15 | 15.0 | mitigaciones 17/17, ia 33/33 |
| C4 | Backend FastAPI y Docker | 15 | 15.0 | servicio 8/8, api_md 1/1, dockerfile 7/7, compose 7/7 |
| C5 | QA, pruebas y evaluación de calidad | 10 | 10.0 | pytest 238/238, matriz 6/6, parciales 5/5 |
| C6 | Seguridad, riesgos y trazabilidad | 10 | 10.0 | riesgos 6/6, secretos 5/5, registro 6/6 |
| C7 | Documentación técnica | 5 | 5.0 | readme 8/8, transferencia 4/4 |
| C8 | Demo y defensa técnica | 10 | 10.0 | guion 9/9, demo 8/8, respaldo 8/8 |

## No compensables

| ID | Criterio | Estado |
|----|----------|--------|
| NC-1 | La solución se ejecuta de punta a punta en el entorno contenerizado | cumple |
| NC-2 | El servicio expone endpoints funcionales y validados | cumple |
| NC-3 | La demo se ejecuta en vivo sobre la solución construida, no sobre material grabado | lo confirma el evaluador |
| NC-4 | Sin credenciales ni datos reales en el repositorio ni en el corpus | cumple |

## Lo que confirma el evaluador

| ID | Qué confirma |
|----|--------------|
| NC-3 | Que la demostración corra en vivo, en la defensa. |
| NC-4 | Que los datos del corpus sean públicos o simulados sin PII real. |

## Entregables

| Entregable | Archivos |
|------------|----------|
| Código y contenedor | Dockerfile, compose.yaml, servicio/main.py |
| README técnico | README.md |
| Matrices de prueba y riesgo | docs/matriz_pruebas.md, docs/matriz_riesgos.md |
| Demo en vivo | ensayo_demo.py, docs/demo_respaldo.md |
| Presentación ejecutiva | docs/defensa.md |

## Lo que este informe no demuestra

- Calidad visual y exposición oral: los verificadores validan la estructura del guion (docs/defensa.md) y su tabla de láminas, pero no evalúan el diseño de docs/presentacion_gate3.pdf, la claridad al exponer ni el ritmo real frente al jurado.
- Tiempos reales en vivo: la duración de la presentación es una referencia aproximada y el ensayo cronometrado (ensayo_demo.py) no contempla cambios de ventana, pausas de explicación ni preguntas imprevistas.
- Comportamiento bajo API externa en producción: la batería automatizada corre en modo simulado (MODELO=simulado) para ser repetible sin red, por lo que no mide latencia, disponibilidad ni límites de cuota de Gemini en tiempo real.
- Rendimiento predictivo de modelos entrenados: ModelLab AI se acota a perfilado determinista, recomendación con citas y preparación ETL; no entrena ni evalúa modelos de machine learning en producción.
- Validación humana y criterio del jurado: el puntaje refleja la rúbrica automatizada local y queda sujeto a la confirmación del evaluador durante la defensa (ver sección anterior).
