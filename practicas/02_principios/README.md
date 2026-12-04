# 02 · Fuentes y principios de Big Data

## Objetivo

Medir las cuatro V con los archivos del proyecto y decidir qué granularidad sirve para cada pregunta. Una observación de afluencia es una línea en un día. Una observación de salud es el conjunto de la ciudad en un día.

## Método

Ejecute `python -m src.perfil`. El módulo cuenta filas, bytes, fechas y etiquetas. Calcula cobertura de calendario, distribución por línea, percentiles semanales y correlación por año. Los dos CSV son fuentes secundarias estructuradas. El catálogo JSON es metadato semiestructurado. Las reseñas en lenguaje natural pertenecen a una práctica auxiliar de texto no estructurado. Un registro de origen aporta el dato, el agregado semanal lo contextualiza y la comparación con una referencia permite evaluar una decisión. [Código](../../src/perfil.py) · [Perfil ejecutado](evidencia/perfil.json)

## Resultados

| Dimensión | Evidencia del corte | Decisión |
|---|---|---|
| Volumen | 54 376 filas y 2 391 661 bytes de movilidad. Salud ocupa 11 013 bytes y contiene 708 fechas. | El volumen real es pequeño y cabe en memoria. Los múltiplos sintéticos se reservan para el benchmark. |
| Velocidad | Hay 7 registros de movilidad por día en 7 768 fechas y un registro diario de salud en 708 fechas. El mayor salto entre fechas consecutivas es un día en ambas series. | La frecuencia del fenómeno es diaria. Obtener lotes del catálogo y registrar fecha de consulta y actualización permite medir revisiones por separado. |
| Variedad | Fechas ISO, identificadores, etiquetas en español, conteos enteros y valores decimales. La movilidad conserva 21 etiquetas para siete líneas. | Normalizar la clave, conservar el texto recibido y unir fuentes solo después de igualar granularidad. |
| Veracidad | Hay 17 227 ausentes de movilidad (31.68 %), 57 valores fraccionarios de L4 y cero claves duplicadas. Salud contiene tres ceros. | Vigilar la completitud en cada nivel y conservar evidencia antes de interpretar un extremo. |

Del 2 de marzo de 2020 al 31 de diciembre de 2021 entran 4 690 registros línea–día. Al sumar las líneas y unir salud quedan 670 días pareados. Los últimos cinco días pertenecen a una semana incompleta, por lo que 665 días forman 95 semanas. Las distribuciones usan los 95 agregados de ciudad. En este periodo, la semana mediana tiene 4 935 975 viajes y 7 723 casos. El máximo semanal de casos alcanza 44 576 y la media, 12 062.43. Esa diferencia con la mediana ilustra el peso de las olas. [Distribución semanal](evidencia/distribucion_semanal.csv)

## Límites

Los registros históricos describen frecuencia de observación, sin medir latencia de publicación ni operaciones por segundo del proveedor. La evolución técnica ilustrada va de un archivo en memoria a un formato columnar, consultas SQL y ejecución distribuida. El beneficio de cada paso se contrasta con mediciones. [Benchmark](../10_benchmark/README.md)
