# 06 · Sentimiento y transferencia entre dominios

## Objetivo

Evaluar cuánto se conserva la polaridad aprendida en dos dominios al clasificar texto de un tercero. Los CSV de movilidad y salud carecen de opiniones de pasajeros.

## Método

Se utilizó *Sentiment Labelled Sentences*, de Kotzias, Denil, de Freitas y Smyth, distribuido por UCI con licencia CC BY 4.0. Contiene oraciones en inglés procedentes de reseñas de Amazon, IMDb y Yelp con polaridad positiva o negativa. Se acredita el corpus y se documentan aquí las transformaciones. [Ficha y licencia, DOI 10.24432/C57604](https://doi.org/10.24432/C57604)

Ejecute `python -m src.sentimiento` o `python -m src.sentimiento --zip ruta/uci.zip` con una copia local. El módulo separa cada etiqueta por la última tabulación, conserva el dominio y elimina duplicados comparando minúsculas y espacios normalizados. Cada evaluación reserva un dominio entero y excluye del entrenamiento cualquier texto repetido de la prueba. El vocabulario TF-IDF de unigramas y bigramas y Naive Bayes multinomial se ajustan en los dos dominios de entrenamiento. [Código](../../src/sentimiento.py)

## Resultados

El ZIP identificado por SHA-256 aporta 3 000 oraciones antes de deduplicar. El macro-F1 da igual peso a las dos clases.

| Dominio reservado | Entrenamiento | Prueba | Macro-F1 | Exactitud |
|---|---:|---:|---:|---:|
| Amazon | 1 992 | 987 | 0.789 | 0.789 |
| IMDb | 1 982 | 997 | 0.730 | 0.733 |
| Yelp | 1 983 | 996 | 0.772 | 0.772 |

El menor macro-F1 se observa al transferir a críticas de cine. Esta comparación mide generalización entre dominios publicados. Los archivos se separan por líneas físicas para conservar caracteres de control embebidos en ciertas reseñas. [Resultado ejecutado, licencia y checksum](evidencia/sentimiento.json)

## Límites

El corpus tiene selección editorial y polaridad binaria. No permite inferir sentimiento sobre Metrobús, COVID-19, servicio o líneas de CDMX. Un estudio de opinión local requeriría una fuente en español con permisos claros, procedencia, política de privacidad y etiquetado validado.
