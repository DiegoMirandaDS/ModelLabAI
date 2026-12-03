# Revisión del alcance
Revisor: Diego Miranda (autorrevisión)
Fecha: 2026-12-03

- Hallazgo 1 (criterio 2): Incluir la ejecución y descarga web del ETL con aprobación humana (RF-04) dentro de Imprescindible elevaba el MVP a 5 funcionalidades principales y consumía el margen destinado a QA y seguridad del Gate 3.
  Decisión: aceptado. Cambio: RF-04 pasó a Deseable (se mantiene en CLI desde el Gate 2 y solo entra a la interfaz web si sobra margen tras cerrar H1–H4), dejando 4 imprescindibles en el MVP.

- Hallazgo 2 (criterio 4): Faltaban casos negativos verificables para entradas inválidas en la carga de CSV y para el arranque en modo real sin clave de API.
  Decisión: aceptado. Cambio: se agregaron CA-02 (HTTP 422 ante archivo vacío, extensión inválida u objetivo inexistente) y CA-06 (HTTP 503 explícito cuando `MODELO=real` sin `GEMINI_API_KEY`).

- Hallazgo 3 (criterio 5): H5 concentra matrices de QA/riesgos, documentación y ensayo de defensa en un bloque de 6 horas.
  Decisión: rechazado. Motivo: corresponde exactamente a la reserva del 30 % del presupuesto (6,0 h sobre 20,0 h disponibles) y sus salidas se verifican de forma continua con CA-08, CA-09 y CA-10 al cierre de cada unidad.

Acierto: la separación entre perfilado determinista en Python (RF-01) y recomendación asistida con citas y modo simulado por defecto (RF-02 y RF-03) reutiliza directamente los módulos validados en el Gate 2 y permite ejecutar toda la pila y la demo en Docker sin depender de una clave externa.
