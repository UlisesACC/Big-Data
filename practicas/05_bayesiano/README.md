# 05 · Regresión bayesiana y alerta con Naive Bayes

## Objetivo

Cuantificar la incertidumbre de H1 y comprobar si el historial de afluencia y casos anticipa un aumento semanal en H2. Ejecute `python -m src.modelos`. [Implementación](../../src/modelos.py)

## Método

Para H1 se estima el total de casos de la semana objetivo con casos y millones de viajes de la semana anterior. Se estandarizan entradas y respuesta con las medias y desviaciones del entrenamiento de cada bloque. Para el diseño con intercepto, el prior de los coeficientes condicionado a la varianza es normal centrado en cero, con covarianza `σ² diag(25,4,4)`. La varianza tiene prior inversa gamma de forma 2 y escala 1. La actualización conjugada produce una distribución t de Student. Los intervalos creíbles se transforman a las unidades originales. El intervalo predictivo para una observación nueva añade la varianza residual. El cálculo es analítico y reproducible. [Coeficientes e intervalos](evidencia/bayes_coef.csv) · [Predicciones por semana](evidencia/pred_bayes.csv)

H2 define aumento cuando los casos de la semana objetivo superan los de la anterior. Gaussian Naive Bayes usa dos niveles rezagados y los cambios anteriores de casos y viajes. El umbral es 0.5. Se compara con la clase mayoritaria de entrenamiento y con repetir el signo del último cambio. La etiqueta de la semana objetivo queda fuera de los predictores. Se pierde una fila más por el segundo rezago. Los bloques usan entrenamiento expansivo y pronósticos de un paso alimentados con historia observada.

| Bloque | Domingos objetivo | Entrenan H1 / H2 | Evalúan |
|---|---|---:|---:|
| V1 | 31 ene–21 mar 2021 | 46 / 45 | 8 |
| V2 | 28 mar–16 may 2021 | 54 / 53 | 8 |
| V3 | 23 may–11 jul 2021 | 62 / 61 | 8 |
| Prueba | 18 jul–26 dic 2021 | 70 / 69 | 24 |

## Resultados

En la prueba de H1, la movilidad tiene una media posterior de **−215.34 casos por millón de viajes previos**, con intervalo creíble de 95 % **[−861.77, 431.10]**, condicionado al historial de casos y al modelo. El coeficiente de los casos previos es 0.944 [0.859, 1.028]. El MAE es 2 105.27 casos y el RMSE, 2 957.42. Los intervalos predictivos de 95 % contienen las 24 observaciones, con amplitud media de 15 348 casos. La cobertura alta se obtiene con bandas amplias. El modelo original OLS sigue documentado en el informe. [Métricas bayesianas por bloque](evidencia/h1_bayes.csv)

| H2 en prueba | Aciertos de alza | Falsas alarmas | Alzas omitidas | Aciertos sin alza | F1 de alza | Precisión promedio (AP) |
|---|---:|---:|---:|---:|---:|---:|
| Naive Bayes | 4 | 11 | 3 | 6 | 0.364 | 0.452 |
| Repetir dirección | 4 | 3 | 3 | 14 | 0.571 | 0.452 |
| Mayoría de entrenamiento | 7 | 17 | 0 | 0 | 0.452 | 0.292 |

H2 contiene siete alzas entre 24 semanas. Al umbral declarado, repetir dirección identifica las mismas cuatro alzas y evita ocho falsas alarmas. AP evalúa el ordenamiento de puntuaciones a través de umbrales y F1 evalúa la decisión binaria elegida. [Todas las métricas de H2](evidencia/h2.csv) · [Probabilidades y decisiones](evidencia/pred_h2.csv)

## Límites

El intervalo de movilidad admite asociaciones de ambos signos. El modelo gaussiano puede asignar masa a conteos negativos. La autocorrelación, los cambios en la detección de casos y la falta de fechas históricas de publicación limitan su uso operativo. V3 contiene ocho semanas de aumento y ninguna de descenso, de modo que una AP alta allí aporta poca información sobre los falsos positivos. Las variantes nuevas necesitarían evaluación prospectiva en fechas aún no utilizadas.
