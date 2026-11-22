# Iranian Churn y alcance de los datos

## Calidad y procedencia {#calidad}

El CSV público de Iranian Churn contiene 3.150 registros, 13 predictores y el objetivo binario Churn. El perfil de ModelLab AI registra cero valores nulos, 495 abandonos y 2.655 permanencias. Hay 300 filas adicionales en repeticiones exactas y 14 grupos con predictores idénticos y etiquetas discordantes. Estos resultados describen este archivo histórico.

Fuentes: [UCI Iranian Churn](https://doi.org/10.24432/C5JW3Z) y [controles reproducibles de ModelLab AI](../datos-prueba-iranian-churn.md).

## Dominio y tiempo de observación {#dominio}

Se observan siete valores 10 en Charge Amount frente al rango documentado 0–9. ModelLab AI conserva esos casos y marca la discrepancia para revisión. Recortar a 9 o borrar filas introduciría una regla sin validar. Charge Amount y Age Group se tratan como ordinales; Tariff Plan, Status y Complains son categorías. UCI describe nueve meses de predictores y el abandono a los doce meses. La ausencia de fechas individuales e identificadores comprobables limita la validación cronológica y por cliente.

Fuentes: [UCI Iranian Churn](https://archive.ics.uci.edu/dataset/563/iranian+churn+dataset) y [decisiones de uso](../datos-prueba-iranian-churn.md).
