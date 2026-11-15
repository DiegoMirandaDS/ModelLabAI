# ModelLab AI

Asistente de preparación de datos y clasificación binaria, desarrollado en la Especialización en Desarrollo con IA Generativa de Skillnest. Python calcula estadísticas de un CSV real; Gemini las interpreta y recomienda un plan mediante chains y herramientas.

## Alcance implementado — bloques 15–22

- Carga y perfilado del dataset público **Iranian Churn**: 3.150 registros y 14 columnas.
- Evaluación léxica de 20 respuestas reales y revisión cualitativa de 10 casos.
- Chain de diagnóstico → preparación → estrategia de modelado.
- Enrutamiento según la intención, fallbacks y captura general de errores.
- Agente con herramientas de perfilado y balance, con trazas de selección verificadas.
- Argumentos estructurados para el balance e historial de conversación en memoria por sesión.
- Pruebas automáticas sin API y evidencias separadas de las corridas reales.

Las recomendaciones no ejecutan ETL ni entrenan modelos. El dataset conserva sus valores originales; las discrepancias se documentan. [Alcance y responsabilidades](docs/intencion-proyecto.md).

## Instalación

Entorno verificado: Python 3.12 en WSL2 / Ubuntu.

```bash
git clone https://github.com/DiegoMirandaDS/ModelLabAI.git
cd ModelLabAI
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m src.demo --modo perfil
```

El CSV de demostración está incluido con [atribución, licencia y huella](data/README.md). `python -m src.datos --descargar` permite recuperarlo de UCI si no está presente y genera el perfil en `docs/evidencias/`.

## Consultas a Gemini

```bash
cp .env.example .env
```

Configurar `GEMINI_API_KEY` y `GEMINI_MODEL` en `.env`. Las evidencias de esta entrega usan `gemini-3.5-flash-lite`. Su disponibilidad y cuota dependen de la cuenta. La clave queda fuera de Git.

```bash
python -m src.demo --modo cadena --consultar
python -m src.demo --modo enrutamiento --mensaje "Revisa la calidad antes del ETL" --consultar
python -m src.demo --modo agente --mensaje "Calcula el balance de Churn en iranian_churn" --consultar
python -m src.demo --modo agente --mensaje "Revisemos el dataset Iranian Churn" \
  --seguimiento "¿Cuántos abandonos hay en ese dataset? Dame solo los conteos." --consultar
```

Cada `--seguimiento` agrega un turno en la misma sesión. El historial se descarta al terminar el proceso. La continuidad y el aislamiento entre sesiones se verifican con un modelo simulado.

Sin `--consultar`, la demostración no llama a Gemini. Las llamadas REST y LangChain registran consumo por separado. La tarifa didáctica histórica del cliente REST no es un precio vigente ni un cargo comprobado.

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
