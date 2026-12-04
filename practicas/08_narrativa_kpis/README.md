# 08 · Narrativa, indicadores y tablero

## Objetivo

Responder qué cobertura tiene la evidencia, cuánto se movió la red, cómo varió con los casos y qué error tendría una decisión de demanda.

## Método

Desde la raíz, ejecute `python -m src.etl`, `python -m src.modelos`, `python -m src.kpis` y `python -m streamlit run src/tablero.py`. DuckDB consulta la versión activa de los Parquet. Los filtros delimitan domingos completos y red o línea. El gráfico sanitario conserva el ámbito de ciudad al cambiar la línea. Los indicadores del modelo solo se muestran si los hashes de sus fuentes coinciden y el intervalo contiene prueba. El usuario puede consultar las filas y descargar el intervalo. [Aplicación](../../src/tablero.py) · [Consultas y fórmulas](../../src/kpis.py)

## Resultados

| Indicador | Fórmula para el filtro elegido | Fuente y actualización | Red, intervalo completo |
|---|---|---|---:|
| Semanas | Número de domingos completos | Tabla semanal, por cierre semanal | 95 |
| Viajes | Suma de viajes del ámbito | Movilidad y calendario semanal, semanal | 473 139 585 |
| Casos CDMX | Suma de confirmados de ciudad | Tabla semanal, por corte sanitario | 1 145 931 |
| Participación | 100 × viajes del ámbito / viajes de red | Movilidad y tabla semanal, semanal | 100 % |
| Pearson | Covarianza de viajes y casos / producto de desviaciones | Pares semanales, al cambiar intervalo o línea | 0.00754 |
| MAE de demanda | Promedio de los valores absolutos de pronóstico menos observado | H3, días objetivo en prueba, por actualización de modelo | 9 639.63 viajes |
| Días con revisión de refuerzo | Fechas distintas con al menos una línea seleccionada dentro del filtro | Regla H3, diaria en prueba | 167 |

En la prueba de interacción, seleccionar L1 cambió la afluencia a 140 022 429 viajes y mantuvo los 1 145 931 casos de ciudad. Para intervalos fuera de prueba, el tablero muestra «Sin dato» en los indicadores predictivos. Los filtros se aplican también a la descarga. [KPIs calculados](evidencia/kpis.json) · [Prueba de filtros](../../tests/test_tablero.py)

## Límites

Una correlación calculada con pocas semanas o con series constantes pierde utilidad. El tablero requiere al menos tres pares y varianza en ambas series para presentar Pearson. Los dos gráficos conservan ejes de unidades distintas. La [presentación interactiva](../../presentacion.html) y su [dashboard HTML autónomo](../../dashboard.html) se pueden abrir después de descargar el repositorio. Streamlit necesita el proceso local en ejecución.
