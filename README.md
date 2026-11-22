# ModelLab AI

Asistente de preparación de datos y clasificación binaria, desarrollado en la Especialización en Desarrollo con IA Generativa de Skillnest. Python calcula estadísticas de un CSV real; Gemini las interpreta y recomienda un plan mediante chains y herramientas.

## Gate 2 · Integración y orquestación

El servicio incluye un corpus técnico indexado, recuperación con citas, medición de latencia y consumo, trazabilidad por consulta y activación supervisada de versiones del prompt. El [ensayo del Gate 2](docs/gate-2-verificacion-local.md) reúne los resultados del clon limpio y la evidencia de los cuatro criterios obligatorios.

## Preparación y orquestación

- Carga y perfilado del dataset público **Iranian Churn**: 3.150 registros y 14 columnas.
- Evaluación léxica de 20 respuestas reales y revisión cualitativa de 10 casos.
- Chain de diagnóstico → preparación → estrategia de modelado.
- Enrutamiento según la intención, fallbacks y captura general de errores.
- Agente con herramientas de perfilado y balance, con trazas de selección verificadas.
- Argumentos estructurados para el balance e historial de conversación en memoria por sesión.
- ETL reproducible por columna, con vista previa, plan validado, copia procesada e informe.
- Pruebas automáticas sin API y evidencias separadas de las corridas reales.

El agente previsualiza las transformaciones y el comando `aplicar` crea la copia procesada. El flujo termina en la preparación de los datos. [Alcance y responsabilidades](docs/intencion-proyecto.md).

## Instalación

Entorno verificado: Python 3.12 en WSL2 / Ubuntu.

```bash
git clone https://github.com/DiegoMirandaDS/ModelLabAI.git
cd ModelLabAI
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
python -m src.demo --modo perfil
```

El CSV de demostración está incluido con [atribución, licencia y huella](data/README.md). `python -m src.datos --descargar` permite recuperarlo de UCI si no está presente y genera el perfil en `docs/evidencias/`.

## Consultas a Gemini

```bash
cp .env.example .env
```

Configurar `GEMINI_API_KEY` y `GEMINI_MODEL` en `.env`. La [revisión del bloque 30](docs/bloque-30-core-decision-personalizacion.md) probó Gemini 3.6 Flash y 3.5 Flash-Lite. La segunda opción quedó como modelo local por disponibilidad de cuota. La clave queda fuera de Git.

```bash
python -m src.demo --modo cadena --consultar
python -m src.demo --modo enrutamiento --mensaje "Revisa la calidad antes del ETL" --consultar
python -m src.demo --modo agente --mensaje "Calcula el balance de Churn en iranian_churn" --consultar
python -m src.demo --modo agente --mensaje "Quiero revisar el dataset Iranian Churn" \
  --seguimiento "¿Cuántos abandonos hay en ese dataset? Dame solo los conteos." --consultar
```

Cada `--seguimiento` agrega un turno en la misma sesión. El historial se descarta al terminar el proceso. La continuidad y el aislamiento entre sesiones se verifican con un modelo simulado.

Sin `--consultar`, la demostración no llama a Gemini. Las llamadas REST y LangChain registran consumo por separado. La tarifa didáctica histórica del cliente REST no es un precio vigente ni un cargo comprobado.

## Preparación ETL

```bash
python -m src.etl analizar --dataset iranian_churn --objetivo Churn --consultar
python -m src.etl aplicar --plan salidas/analisis/plan_etl.json
```

`analizar` guarda el plan JSON y el informe de vista previa. Sin `--consultar`, usa reglas locales. Con Gemini se puede ajustar la solicitud mediante `--mensaje`.

`aplicar` valida la huella del CSV y genera un CSV nuevo, el informe de ejecución y el registro de autorización. Usa `--salida` en cualquiera de los comandos para elegir un directorio nuevo. [Límites de autonomía y evidencia del bloque 23](docs/bloque-23-core-limites-autonomia.md).

## Consulta del corpus técnico

La indexación y la consulta usan el modelo y la clave configurados en `.env`.

```bash
python -m src.rag_indice indexar
python -m src.rag "¿Qué hago con el código 10 de Charge Amount?"
```

El índice persistente se puede actualizar con el mismo comando de indexación. La consulta filtra los fragmentos antes de generar y devuelve fuentes con el archivo y la sección correspondiente. Los eventos se guardan en `salidas/rag/trazas.jsonl`. La opción `--registro salidas/rag/mediciones.jsonl` guarda la medición asociada al mismo identificador.

[Corpus e indexación](docs/bloque-24-practica-indice.md) · [Trazabilidad](docs/bloque-31-practica-trazabilidad.md) · [Supervisión de prompts](docs/bloque-32-core-gobernanza.md) · [Verificación local del Gate 2](docs/gate-2-verificacion-local.md).

## Pruebas y evidencias

```bash
python -m pytest -v
```

La suite usa datos locales y modelos simulados: no consume tokens. Comprueba el cliente previo, el CSV original y variantes controladas, las métricas, las dependencias entre pasos, todas las rutas y los fallos simulados.

Para reproducir las verificaciones reales —consumen cuota—:

```bash
python -m src.evaluacion --ejecutar
python -m src.demo --evidencias --consultar
```

Los comandos conservan resultados ya completados para el mismo modelo y entrada. La revisión cualitativa es un registro de la muestra evaluada; no se reemplaza con una puntuación automática.

## Documentación

El [índice de documentación](docs/README.md) organiza el material por tema, bloque y tipo de actividad. Incluye las entregas anteriores y un [índice de evidencias](docs/evidencias/README.md).

- [Iranian Churn: datos reales de prueba](docs/datos-prueba-iranian-churn.md).
- [Revisión y límites de las métricas — core 17](docs/bloque-17-core-limites-metrica.md).
- [Verificación de la orquestación — core 20](docs/bloque-20-core-verificacion-orquestacion.md).
- [Agente con herramientas — práctica 21](docs/bloque-21-practica-agente-herramientas.md).

## Autor

Diego Miranda
