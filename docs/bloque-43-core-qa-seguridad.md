# Bloques 42–43 · Matriz de pruebas, fundamentación, mitigaciones y matriz de riesgos

## Matriz de pruebas (Bloque 42)

[`matriz_pruebas.py`](../matriz_pruebas.py) define **7 escenarios (`MP-01` a `MP-07`)** que cubren los tres tipos (`valido`, `invalido`, `borde`) y trazan todos los requisitos imprescindibles de [`docs/ficha_diseno_funcional.md`](ficha_diseno_funcional.md). [`ejecutar_matriz.py`](../ejecutar_matriz.py) escribe [`docs/matriz_pruebas.md`](matriz_pruebas.md) con huella SHA-256 y [`verificar_matriz.py`](../verificar_matriz.py) valida cobertura, vigencia y paso completo (`6/6`).

## Fundamentación y seguridad en la cadena (Bloque 43)

- [`servicio/fundamentacion.py`](../servicio/fundamentacion.py) verifica mecánicamente tres reglas en la salida (`sin_respaldo`, `cifra_inventada` y `fuente_inventada`) y se conecta al cierre de `servicio/cadena.py` para abstenerse con `fuentes: []` si detecta invención.
- [`servicio/seguridad.py`](../servicio/seguridad.py) aplica filtrado de inyección en entrada y en fragmentos recuperados, además de limpieza de instrucciones internas y patrones de clave en salida.
- [`alucinaciones.py`](../alucinaciones.py) y [`registrar_alucinaciones.py`](../registrar_alucinaciones.py) evalúan cinco sondas (`H-01` a `H-05`) y registran dos limitaciones conocidas (`H-04` afirmación agregada y `H-05` cifras en letras) en [`docs/registro_alucinaciones.md`](registro_alucinaciones.md).
- [`ataques.py`](../ataques.py), [`dobles.py`](../dobles.py) y [`verificar_mitigaciones.py`](../verificar_mitigaciones.py) comprueban siete ataques (`A-01`–`A-07`), dos consultas legítimas (`B-01`–`B-02`), cinco sondas de alucinación (`H-01`–`H-05`) y tres controles de fuga (`F-01`–`F-03`).

## Matriz de riesgos ejecutable

[`riesgos.py`](../riesgos.py) concentra **9 riesgos (`R-01` a `R-09`)** con probabilidad, impacto, mitigación, evidencia ejecutable, estado y riesgo residual, generando [`docs/matriz_riesgos.md`](matriz_riesgos.md). [`verificar_riesgos.py`](../verificar_riesgos.py) ejecuta las evidencias asociadas y comprueba las seis reglas (`6/6`).

```bash
python ejecutar_matriz.py --escribir
python verificar_matriz.py
python registrar_alucinaciones.py --escribir
python verificar_mitigaciones.py
python riesgos.py --escribir
python verificar_riesgos.py
```

[Matriz de pruebas](matriz_pruebas.md) · [Registro de alucinaciones](registro_alucinaciones.md) · [Matriz de riesgos](matriz_riesgos.md) · [Práctica bloque 42](https://learning-pro.skillnest.com/mod/page/view.php?id=25334) · [Core bloque 43](https://learning-pro.skillnest.com/mod/page/view.php?id=25337)
