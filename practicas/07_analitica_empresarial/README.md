# 07 · Analítica empresarial y prioridades de servicio

## Objetivo

Pasar de dos preguntas retrospectivas de salud y una de demanda a una decisión operativa que pueda auditarse por línea y fecha.

## Método

Ejecute `python -m src.modelos` y luego `python -m src.diagnostico`. La parte descriptiva informa conteos y distribuciones. La diagnóstica compara asociaciones por periodo y errores por línea y día. La predictiva contrasta modelos de un paso con referencias temporales. La prescriptiva usa únicamente predicción e información de entrenamiento al decidir una prioridad. [Modelos y regla](../../src/modelos.py) · [Diagnóstico](../../src/diagnostico.py)

H3 pronostica viajes de una línea al día siguiente. Ridge con penalización L2 de 1 combina la interacción categórica línea–día de semana, rezagos de uno y siete días y promedio de los siete días anteriores. Se ajustan codificación y escalamiento en cada bloque. Las siete líneas de una fecha siempre quedan juntas. Los bloques de H3 empiezan el lunes de cada bloque sanitario y acaban el domingo final. La elección del modelo usa el **MAE medio de los tres bloques de desarrollo**. La prueba va del 12 de julio al 26 de diciembre de 2021.

## Resultados

| Pronóstico H3 | MAE V1 | MAE V2 | MAE V3 | MAE de prueba | RMSE de prueba | WAPE de prueba |
|---|---:|---:|---:|---:|---:|---:|
| Día anterior | 18 557 | 19 876 | 22 555 | 28 187 | 44 662 | 20.68 % |
| Mismo día de la semana anterior | 7 037 | 8 785 | 5 005 | 9 640 | 20 989 | 7.07 % |
| Ridge | 7 167 | 8 187 | 8 258 | 12 577 | 19 174 | 9.23 % |

En prueba hay 1 176 observaciones línea–día y 3 430 en el ajuste final. La referencia semanal gana por el criterio de selección. Ridge tiene mejor RMSE en prueba, resultado que da peso adicional a los errores grandes. Para H2, repetir la dirección previa alcanza F1 de 0.571 y GaussianNB de 0.364. [H3 por bloque](evidencia/h3.csv) · [H2 y matrices de confusión](../05_bayesiano/README.md)

**Diagnóstico.** En las 95 semanas, Pearson viajes–casos es 0.0075 y Spearman −0.0824. Pearson pasa de 0.100 en las semanas de 2020 a −0.444 en las de 2021. Las líneas forman parte del total de la red, así que sus correlaciones con ese total tienen un componente aritmético. Para el predictor semanal de demanda, L1 concentra el mayor MAE (18 406 viajes), mientras L7 presenta el mayor WAPE (9.14 %). El 24 de diciembre en L1 se pronosticaron 394 621 viajes y se observaron 194 799. El calendario ofrece una hipótesis para investigar ese error. [Pearson](evidencia/matriz_pearson.csv) · [Spearman](evidencia/matriz_spearman.csv) · [Errores por línea](evidencia/error_linea_id.csv) · [Errores por día de semana](evidencia/error_dia.csv) · [Mayores errores](evidencia/mayores_errores.csv)

**Regla prescriptiva.** Para cada línea y día de semana se calcula el percentil 90 de los viajes observados en el entrenamiento. Si la predicción supera ese umbral, se ordena el exceso en viajes. Se propone revisar como máximo una línea por día, con desempate por número de línea. El 12 de julio se señaló L5 con 157 810 viajes previstos, umbral de 135 137.1 y 156 094 observados después. Se señalaron 167 de 168 días. La frecuencia indica que la regla sirve para ordenar una revisión diaria y discrimina poco los días excepcionales. [Decisión completa por línea y fecha](evidencia/refuerzos.csv) · [Configuración](evidencia/regla.json)

**Analítica cognitiva experimental.** Un Qwen local recibió solamente los dos WAPE de referencia. El primer texto libre perdió una cifra y atribuyó el otro porcentaje a ambas frases. Se conservó ese resultado rechazado. En el segundo ensayo llama.cpp eligió entre formulaciones permitidas por una gramática construida con las métricas y sus etiquetas. El validador comprobó cifras, atribución y orden. Esta modalidad aporta redacción controlada; el cómputo analítico se realiza en Python. [Primer borrador](evidencia/primer_borrador_llm.json) · [Salida verificada](evidencia/resumen_llm.json) · [Reproducir el experimento](../../docs/llm.md)

## Límites

La prueba es retrospectiva y usa rezagos que se suponen publicados al emitir cada pronóstico. La fuente carece de ocupación por unidad, capacidad, frecuencia de servicio, presupuesto y disponibilidad de flota. Por ello la recomendación es una prioridad de revisión humana. El ejercicio no demuestra que desplegar vehículos reduzca esperas, saturación o contagios.
