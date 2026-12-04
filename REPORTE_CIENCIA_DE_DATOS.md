# Metrobús y COVID-19 en la Ciudad de México
## Informe de datos y plan de trabajo aplicado · Big Data, ESCOM–IPN

## Entrega implementada para ESCOM

### Alcance

La pregunta sanitaria se refiere a COVID-19 confirmado por fecha de ingreso y entidad de la unidad médica. El periodo analítico va del 2 de marzo de 2020 al 31 de diciembre de 2021. Se estudia si los viajes rezagados agregan información predictiva una vez conocido el historial de casos. Las fuentes no identifican quién viajó o dónde adquirió la infección. Una segunda pregunta, independiente de ese vínculo sanitario, examina si la demanda de cada línea puede anticiparse para priorizar una revisión de servicio.

### Análisis y diseño

El histórico completo aporta 54 376 filas línea–día de movilidad y 708 fechas de salud. El 31.68 % de las afluencias son nulas y todas preceden al primer dato de su línea. Se conservan el extremo de L1 y la precisión de L4. El cruce utiliza 4 690 observaciones de movilidad y 670 fechas pareadas. El calendario completo aporta 95 semanas y descarta los cinco días posteriores al último domingo. Hay 473 139 585 viajes y 1 145 931 casos en las semanas conservadas. La mediana de casos es 7 723 y el máximo, 44 576. Pearson red–casos es 0.0075, con 0.100 en 2020 y −0.444 en 2021. Para rangos, Spearman es −0.0824 en todo el periodo. Tanto el signo como la magnitud dependen del periodo y de cómo se mide la asociación. [Distribuciones y cobertura](practicas/02_principios/README.md) · [Matrices y diagnóstico del error](practicas/07_analitica_empresarial/README.md)

El flujo mantiene tres unidades de análisis distintas y separa casos de línea–día hasta sumar la movilidad de ciudad. Las variables de H1 y H2 se construyen con información anterior al domingo objetivo. H3 usa línea, día de semana y viajes observados antes del día objetivo. Se ajustan transformaciones dentro de cada bloque, se preserva el orden temporal y se selecciona la regla de H3 en desarrollo. La fecha de publicación histórica de cada observación no está disponible, por lo que la evaluación supone disponibilidad de los rezagos. [Arquitectura y linaje](docs/arquitectura.md)

### Implementación y resultados

| Pregunta | Unidad, diseño y métrica | Resultado fuera de muestra | Lectura para la evaluación |
|---|---|---|---|
| H1. ¿Mejora el pronóstico de casos al añadir movilidad rezagada? | Ciudad–semana. OLS original y extensión bayesiana frente a persistencia. MAE en casos. | OLS obtuvo 2 100.51 frente a 2 194.75 de persistencia, pero solo ganó en 1 de 3 bloques previos y en 11 de 24 semanas de prueba. La extensión bayesiana dio MAE 2 105.27 e intervalo creíble de 95 % de −861.77 a 431.10 casos por millón de viajes. | El historial de casos sigue siendo la referencia. El intervalo admite asociaciones de ambos signos y la evaluación muestra sensibilidad al periodo. |
| H2. ¿Subirán los casos la semana siguiente? | Ciudad–semana. Naive Bayes gaussiano, mayoría y dirección previa. F1, precisión, sensibilidad y AP. | De siete alzas, tanto Naive Bayes como repetir dirección detectaron cuatro. Hubo 11 falsas alarmas en Naive Bayes y tres al repetir dirección. F1 de 0.364 y 0.571, respectivamente. | Si cada alerta exige una revisión, el coste de ocho falsas alarmas adicionales importa junto con la sensibilidad. |
| H3. ¿Cuántos viajes habrá mañana en cada línea? | Línea–día. Una y siete jornadas de rezago frente a Ridge. MAE, RMSE, WAPE y sesgo. | En 1 176 observaciones, el rezago semanal dio MAE 9 639.63 y WAPE 7.07 %. Ridge obtuvo 12 577.48 y 9.23 %, aunque tuvo menor RMSE. | Para la pérdida absoluta elegida en desarrollo se conserva el rezago semanal. L1 concentra los errores absolutos grandes. |

La regla por línea y día usa percentiles aprendidos en entrenamiento. Recomienda como máximo una revisión diaria y señaló 167 de 168 días. Sin datos de capacidad, flota o carga por unidad no se puede estimar el beneficio de desplegar vehículos. La práctica de sentimiento estudia la transferencia entre dominios de reseñas públicas. El resumen con LLM conserva la respuesta libre rechazada y una formulación controlada cuya atribución de cifras se verificó. [Resultados bayesianos y de clasificación](practicas/05_bayesiano/README.md) · [Regla y resultados por día](practicas/07_analitica_empresarial/README.md) · [Sentimiento](practicas/06_sentimiento/README.md)

Se materializó un lago Parquet consultado por DuckDB y Spark SQL. El clúster Compose terminó el trabajo tras perder un worker que tenía una tarea activa y reprodujo los 665 totales línea–semana de pandas. El benchmark registró 27 mediciones de tiempo, memoria y almacenamiento. Las escalas 10× y 100× son réplicas sintéticas independientes por clave únicamente para probar rendimiento. El tablero de Streamlit y los dos HTML conservan el alcance geográfico de los casos. [Clúster](practicas/03_cluster_nube/README.md) · [Benchmark](practicas/10_benchmark/README.md) · [Tablero y siete indicadores](practicas/08_narrativa_kpis/README.md)

**Material para la defensa.** La matriz curricular reúne las diez prácticas y sus archivos ejecutables. La bitácora identifica la revisión y el resultado de cada fase desde cero, así como los fallos de ejecución o interpretación que se corrigieron. [Mapa tema–archivo](docs/mapa_programa.md) · [Bitácora](docs/verificacion.md) · [Instrucciones desde un clon](README.md)

## Auditoría y plan iniciales conservados

El texto que sigue documenta el estado auditado en la revisión inicial del repositorio y las propuestas formuladas en ese momento. Los pasajes que describen trabajo pendiente pertenecen a ese corte histórico. Las secciones anteriores documentan la implementación posterior.

**Pregunta de investigación.** Al cierre de una semana, ¿conocer la afluencia del Metrobús ayuda a anticipar los casos confirmados que se registrarán en unidades médicas de la CDMX la semana siguiente? La unidad para esta pregunta es la **semana de la ciudad**. Para estudiar la demanda de transporte, la unidad es **una línea en un día**. Cambiar de unidad cambia tanto el tamaño de la muestra como la interpretación.

**Resultado central.** En las 95 semanas completas hubo 473 139 585 viajes y 1 145 931 casos. En las últimas 24 semanas, añadir viajes al historial de casos permitió reducir el error absoluto medio a 2 101 casos, frente a 2 195 al repetir el último conteo. Al repetir la comparación en tres bloques anteriores, la regresión con afluencia obtuvo un error medio de 2 812 casos frente a 2 414 de la referencia. La mejora del último tramo, de 4.3 %, depende del periodo. Para el pronóstico sanitario mantendría la persistencia como referencia operativa. Para el caso de uso de transporte, la regularidad semanal ofrece una señal más clara.

**Alcance de la revisión.** Se inspeccionaron los dos notebooks, los CSV, las plantillas y ambos HTML. Se recalcularon desde las fuentes los conteos, las semanas, las métricas del modelo y las pruebas adicionales de este informe. Los 95 registros semanales y sus siete líneas coinciden con los datos incorporados en ambos HTML. La evidencia de ejecución de Jupyter que conserva el notebook principal cubre 3 de sus 9 celdas de código. Las 6 restantes, incluida la generación de los HTML, tienen el contador de ejecución vacío en la versión revisada. [Versión del repositorio auditada](https://github.com/UlisesACC/Big-Data/tree/e19de0be1032a223f296e8063b45bc40f1c31c6a)

### Diagnóstico de la entrega

| Componente | Evidencia disponible | Trabajo que falta para defenderlo en ESCOM |
|---|---|---|
| Exploración y calidad | Historial por línea, control de claves, panel semanal, distribuciones y matrices | Formalizar el contrato de datos. Documentar los decimales de L4 y preservar el valor original al tratar anomalías. |
| Características y modelado | Agregación diaria y semanal, dos predictores rezagados, dos regresiones OLS y persistencia | Registrar la fecha de disponibilidad de cada variable. Incorporar la validación por bloques y los casos de uso adicionales al flujo reproducible. |
| Ejecución Big Data | CSV en Git, cálculo local con pandas/NumPy y dos HTML autocontenidos | Materializar Parquet, identificar versiones de insumos, probar reprocesos y medir tiempo, memoria y lectura con cargas crecientes. |
| Comunicación y reproducción | [Presentación](presentacion.html), [dashboard](dashboard.html) y [notebook principal](metrobus_covid.ipynb) | Ejecutar desde un entorno limpio, guardar las salidas y fijar dependencias. El EDA histórico busca un CSV de julio de 2026 fuera de la raíz y contiene una instalación interactiva de librerías. |

## 1. Exploración y calidad de datos

### 1.1 Fuentes, significado y tamaño efectivo

La tabla de movilidad contiene `_id`, `fecha`, `anio`, `mes`, `linea` y `afluencia`. La clave analítica es la pareja fecha–línea. El identificador de fila sirve para rastrear el registro. Año y mes duplican información de la fecha. La afluencia mide viajes registrados y una persona puede contribuir varias veces. [CSV de movilidad](afluencia_metrobus.csv) · [Ficha del conjunto de SEMOVI](https://datos.cdmx.gob.mx/dataset/afluencia-diaria-de-metrobus-cdmx)

El archivo sanitario conserva `Fecha` y `Ciudad de México`. El código de MexiCOVID19 selecciona las clasificaciones finales 1, 2 y 3 y agrupa por entidad de la unidad médica y fecha de ingreso. Una persona atendida en CDMX puede vivir fuera de ella. Ingreso, publicación del registro y contagio son fechas distintas. El desenlace estudiado es **COVID-19 confirmado**, con cobertura de ciudad. Ampliarlo a influenza u otras enfermedades respiratorias exigiría otra serie, su definición de caso y un periodo común. [CSV de salud](datos/covid19_cdmx.csv) · [Procesamiento de la fuente sanitaria](https://github.com/mexicovid19/Mexico-datos/blob/a31057626f6a82e79f1070c5d45267d0d5eed602/codigo/parsers.py)

| Etapa | Registros | Interpretación |
|---|---:|---|
| Afluencia publicada en el repositorio | 54 376 | 7 líneas × 7 768 fechas consecutivas, del 26/07/2005 al 31/10/2026. Hay 37 149 valores de afluencia observados. |
| Salud publicada en el repositorio | 708 | Una fecha por fila, entre el 27/02/2020 y el 03/02/2022. Hay 708 valores observados, incluidos tres ceros. |
| Movilidad dentro del corte del estudio | 4 690 | 7 líneas × 670 días, del 02/03/2020 al 31/12/2021. Cobertura completa de las siete líneas. |
| Cruce diario de red con salud | 670 | Un total de red y un conteo sanitario por fecha. Sumar las líneas **antes** del cruce evita multiplicar los casos por siete. |
| Semanas de lunes a domingo | 95 | 665 días. Los cinco días del 27 al 31/12/2021 quedan fuera porque su semana cierra en enero. |
| Objetivos con antecedente de una semana | 94 | El primer domingo aporta el antecedente. Los siguientes 70 objetivos forman el entrenamiento y los últimos 24 la prueba. |

### 1.2 Qué reveló la auditoría del CSV

| Línea | Primer valor observado | Faltantes históricos | Viajes en las 95 semanas | Participación |
|---|---|---:|---:|---:|
| L1 | 26/07/2005 | 0 | 140 022 429 | 29.59 % |
| L2 | 17/12/2008 | 1 240 | 64 578 816 | 13.65 % |
| L3 | 09/02/2011 | 2 024 | 57 997 480 | 12.26 % |
| L4 | 02/04/2012 | 2 442 | 29 758 333 | 6.29 % |
| L5 | 06/11/2013 | 3 025 | 67 946 583 | 14.36 % |
| L6 | 23/01/2016 | 3 833 | 65 059 858 | 13.75 % |
| L7 | 02/05/2018 | 4 663 | 47 776 086 | 10.10 % |

1. **Completitud.** Los 17 227 faltantes representan el 31.68 % del histórico. Todos preceden al primer valor observado de la línea correspondiente. Esa primera fecha documenta cobertura en el archivo. Afirmar que corresponde a una inauguración requiere un catálogo operativo. Imputar estas filas con cero introduciría años artificiales de demanda nula.
2. **Claves y dominio.** Las 21 etiquetas originales de línea se reducen a siete identificadores al normalizar acentos y mayúsculas y extraer el número. Se obtuvo cero claves fecha–línea repetidas, cero fechas inválidas y cero discrepancias de año o mes respecto de la fecha. El histórico tiene cero afluencias observadas negativas y cero afluencias iguales a cero. En salud los tres ceros son valores válidos y se distinguen de un dato ausente.
3. **Precisión.** Hay **57 afluencias fraccionarias**, todas en L4. Son 56 registros entre el 01/01 y el 25/02/2025 y uno del 01/01/2026. Por ejemplo, el 01/01/2025 se registró 32 045.00407. El origen de esas fracciones queda por documentar. Conviene conservar el literal original y su precisión en la capa de ingesta. Ninguna fracción entra al periodo pandémico seleccionado. Generalizar al histórico la conversión del panel a enteros podría truncar información.
4. **Extremos y trazabilidad.** El máximo histórico es 3 032 667 en L1 el 26/07/2005. El siguiente mayor valor del archivo es 619 643. La diferencia justifica revisar unidad, fuente y registros vecinos. En el EDA histórico se copia el original y se anula ese máximo. El bloque aparece dos veces y la segunda pasada puede reemplazar la copia del valor original por el valor ya anulado. Consolidar ese bloque y conservar el CSV fuente permite repetir la decisión. El registro extremo queda fuera del modelo sanitario. [EDA histórico](01_eda_historico.ipynb)

### 1.3 Distribuciones, calendario y asociación

| Serie semanal | Mínimo | Q1 | Mediana | Media | Q3 | Máximo |
|---|---:|---:|---:|---:|---:|---:|
| Viajes de la red | 2 030 229 | 3 890 465 | 4 935 975 | 4 980 417 | 6 005 918 | 8 773 966 |
| Casos confirmados | 17 | 4 807.5 | 7 723 | 12 062 | 15 430.5 | 44 576 |

Los cuartiles emplean interpolación lineal. El máximo de casos ocurrió en la semana que cerró el 10/01/2021 y el mínimo de viajes en la que cerró el 10/05/2020. En salud, la distancia entre media y mediana refleja el peso de las semanas de las olas. En movilidad, los 475 días de lunes a viernes promediaron 794 254 viajes frente a 504 572 en los 190 sábados y domingos, una diferencia del 36.5 %. Los festivos conservan el día de semana que les corresponde. Esa regularidad motiva una referencia de pronóstico a siete días para cada línea.

| Comparación red–casos | Pares | Coeficiente | Lectura |
|---|---:|---:|---|
| Totales en la misma semana | 95 | Pearson 0.008 | Relación lineal global cercana a cero. |
| Cambios respecto de la semana anterior | 94 | Pearson 0.251 | Los cambios contemporáneos tienden a acompañarse débilmente. |
| Rangos de totales / rangos de cambios | 95 / 94 | Spearman −0.082 / 0.147 | Al usar rangos, la asociación en cambios conserva el signo y se atenúa. |
| Totales en 2020 / 2021, por año del domingo | 43 / 52 | Pearson 0.100 / −0.444 | La relación varía entre tramos de distinta duración y distintas fases epidémicas. |
| Viajes esta semana y casos una semana después | 94 | Pearson −0.027 | El total de viajes de la semana previa presenta poca asociación lineal por sí solo con los casos de la semana objetivo. |

La matriz incluye casos, total de red y siete líneas. Parte de la correlación red–línea es aritmética porque el total contiene esa línea. Comparar casos de CDMX con L1 o L5 tampoco identifica exposición de sus pasajeros. La oferta de servicio, las restricciones, las pruebas, la búsqueda de atención y la decisión de viajar durante una ola son posibles fuentes de confusión. El panel permite evaluar **asociación ecológica y utilidad predictiva**. Estimar un efecto causal requeriría un diseño de identificación y datos de exposición o un grupo de comparación adecuados.

**Orden de los controles al crecer el volumen.** Primero validar esquema, fechas, dominio y claves en cada lote. Luego verificar exactamente duplicados intra e interlote, calendario y suma de líneas mediante agrupaciones por clave. Después calcular cuantiles de afluencia por línea, año y día de semana y revisar extremos con su contexto. Las frecuencias y sumas se pueden acumular por partición. Para distribuciones grandes se pueden emplear cuantiles aproximados y una muestra estratificada para las gráficas, dejando exactos los conteos de integridad y verificando en detalle los registros señalados.

## 2. Ingeniería de características aplicada

El **origen de pronóstico** es el instante en que habría que emitir la predicción. Para salud, al cierre del domingo de la semana $t$ se intenta estimar el conteo de la semana $t+1$. Para demanda, al terminar el día $d$ se estima la afluencia del día $d+1$ para cada línea. El proceso debe almacenar tanto la fecha del fenómeno como la fecha en que el valor estuvo disponible.

| Característica | Cálculo y unidad | Uso, disponibilidad y cautela |
|---|---|---|
| Historial sanitario | Casos en $t$, $t-1$ y cambio entre ambos | El modelo actual usa el último conteo. Probar el cambio como indicador de crecimiento. Si el reporte se publica tarde, desplazar el origen o usar el último valor publicado. |
| Movilidad reciente | Viajes de red en $t$ divididos entre un millón, cambio absoluto y media móvil de las últimas cuatro semanas | El escalamiento permite interpretar el coeficiente por millón de viajes. Formar las ventanas con fechas consecutivas y solo con entradas disponibles al origen. |
| Mezcla de movilidad | Viajes de una línea divididos entre el total semanal de red, o razón entre viajes de fin de semana y de lunes a viernes | Usar una o pocas proporciones justificadas. Las siete proporciones suman uno. Además, incluir el total y las siete líneas en OLS introduciría una dependencia lineal exacta. |
| Calendario de la demanda | Día de semana objetivo, mes, fin de semana y, si se integra un calendario fechado, festivo | Codificar día y línea con indicadores en un modelo lineal agrupado. El número de línea es una categoría. Una codificación seno/coseno del calendario es una alternativa compacta que se debe contrastar con indicadores. |
| Demanda de cada línea | Para la fecha objetivo, afluencia a uno y siete días, media de días previos equivalentes y tendencia reciente | Ordenar por fecha dentro de cada línea. Construir rezagos por diferencia real de fechas y marcar los huecos. En un panel histórico, omitir las fechas anteriores al inicio de cobertura de cada línea. |
| Calidad y revisiones | Número de líneas y días observados, indicador de dato corregido, fecha de descarga y versión de fuente | Sirven para decidir si emitir el pronóstico y para reconstruirlo. Un indicador generado tras una revisión futura solo puede usarse desde esa revisión. |

En una tabla indexada por **semana objetivo**, la convención equivalente es `casos.shift(1)` y `viajes.shift(1)`. Una media de cuatro antecedentes se obtiene con `casos.shift(1).rolling(4, min_periods=4).mean()` sobre el calendario semanal continuo. Comparar los modelos sobre las mismas fechas válidas impide que una aparente mejora provenga de descartar semanas difíciles. Para Ridge, ajustar el estandarizador dentro de cada entrenamiento. Si se ensaya `log1p(casos)`, invertir la transformación y medir el error en casos, comprobando el sesgo en los picos. Con 70 semanas de desarrollo conviene introducir pocas variables a la vez.

## 3. Tres problemas de Ciencia de Datos y cómo evaluarlos

| Caso e hipótesis comprobable | Objetivo y características | Modelos de comparación | Métrica y criterio |
|---|---|---|---|
| **H1. Pronóstico sanitario.** Añadir movilidad reduce el error de anticipar casos respecto a repetir el último conteo. | Regresión semanal de $C_{t+1}$. Usar $C_t$ y viajes de red de $t$. Como extensión, comparar un cambio previo y una media móvil. | Persistencia, OLS con historial, OLS con historial y viajes. Como extensión, Ridge con penalización elegida dentro del desarrollo. | MAE primario en casos, RMSE para errores grandes, sesgo firmado y R². Comparar las diferencias de error en las mismas fechas y la estabilidad por bloque. |
| **H2. Alerta de crecimiento.** El cambio reciente de casos y viajes ayuda a detectar si los casos subirán la semana siguiente. | Clasificación $y_{t+1}=1$ si $C_{t+1}>C_t$ y 0 en otro caso. Predictores candidatos: últimos casos, último cambio sanitario y cambio de viajes disponible. | Referencias de clase mayoritaria aprendida en entrenamiento y de repetir la última dirección. Se propone una regresión logística regularizada. | Precisión y sensibilidad de la clase «sube», F1, precisión media (AP) y matriz de confusión. Elegir el umbral en desarrollo según el costo de omitir alzas y falsas alertas. Mostrar siempre el número de positivos. |
| **H3. Pronóstico de demanda por línea.** La afluencia del mismo día de la semana anterior anticipa mejor la demanda que la del día previo. Un modelo con calendario podría mejorar esa referencia. | Regresión diaria de viajes de cada línea en $d+1$. Línea, día de semana objetivo, viajes con rezagos 1 y 7 respecto del objetivo y medias históricas por línea. | Referencias de ayer y del mismo día de la semana pasada. Se propone Ridge agrupado con indicadores de línea y calendario. | MAE en viajes y WAPE de red, definido como suma de errores absolutos entre suma de viajes observados. Informar también MAE y WAPE por línea. Separar por fecha todas las líneas a la vez. |

### Evidencia disponible para decidir qué desarrollar

**H1 — regresión estimada.** Con entrenamiento hasta el 11/07/2021, el ajuste fue $\widehat C_{t+1}=1876.38+0.9471C_t-218.39V_t$, con $V_t$ en millones de viajes. Al mantener fijo el conteo previo, un millón de viajes adicionales se asocia en el ajuste con 218 casos menos en la semana objetivo. El signo puede recoger la respuesta de la movilidad a las olas o variables omitidas. La interpretación defendible es condicional y predictiva.

| Modelo en las 24 semanas del 18/07 al 26/12/2021 | MAE | RMSE | R² | Sesgo medio, pronóstico menos observado |
|---|---:|---:|---:|---:|
| Persistencia | 2 194.75 | 3 016.04 | 0.935 | +689.33 |
| OLS con historial | 2 415.03 | 3 059.72 | 0.934 | +879.40 |
| OLS con historial y viajes | 2 100.51 | 2 955.07 | 0.938 | +384.68 |

**Prueba adicional de estabilidad realizada para este informe.** Dentro de las primeras 70 semanas objetivo se usaron entrenamientos expansivos de 46, 54 y 62 semanas. Cada ajuste se mantuvo fijo en las ocho semanas siguientes y se pronosticó un paso con el historial observado hasta cada origen. Las últimas 24 semanas de la evaluación original quedan fuera de estos tres bloques. En la última columna, un valor positivo significa que añadir historial y viajes superó a persistencia.

| Bloque de validación | Semanas de entrenamiento | MAE persistencia | MAE OLS historial | MAE OLS historial y viajes | Ventaja frente a persistencia |
|---|---:|---:|---:|---:|---:|
| 31/01–21/03/2021 | 46 | 3 617.75 | 4 467.32 | 4 314.97 | −697.22 |
| 28/03–16/05/2021 | 54 | 1 395.13 | 1 774.75 | 1 330.42 | +64.71 |
| 23/05–11/07/2021 | 62 | 2 229.88 | 2 133.35 | 2 791.72 | −561.85 |
| **24 predicciones de validación reunidas** | — | **2 414.25** | **2 791.81** | **2 812.37** | **−398.12** |

La regresión completa gana a persistencia en **uno de tres bloques** de desarrollo. En la prueba final tiene mejor MAE agregado, pero su error absoluto es menor en solo **11 de 24 semanas**. Su mayor fallo ocurre el 18/07/2021, con 28 274 casos observados frente a 20 844 estimados. En las siete semanas de prueba con alza, el MAE fue 2 963 y el sesgo −2 919. En las 17 restantes, el MAE fue 1 745 y el sesgo +1 745. Esta separación usa el resultado observado **después** de emitir cada pronóstico y sirve para diagnosticar errores. El R² de 0.935 de la propia persistencia muestra por qué un R² alto, aislado, resulta insuficiente para elegir el modelo.

**H2 — referencia calculada y clasificador propuesto.** Hubo 41 alzas entre los 70 objetivos de entrenamiento y 7 entre los 24 de prueba. Repetir el signo del cambio anterior en la prueba produjo 4 verdaderos positivos, 3 falsos positivos, 3 falsos negativos y 14 verdaderos negativos. La exactitud fue 75.0 %, pero la alerta detectó solo 4 de 7 alzas. Precisión y sensibilidad fueron 57.1 %. La prevalencia de prueba fue 29.2 %. Evaluar una logística exigiría registrar qué probabilidades y umbrales produjo en cada bloque. Deben reportarse los tamaños efectivos una vez construidos sus rezagos.

**H3 — referencia calculada y regresión propuesta.** Para las 168 fechas del 12/07 al 26/12/2021, se emitieron 1 176 pronósticos línea–día de un paso con datos retrospectivos. Repetir la afluencia de ayer dio MAE de **28 187 viajes por línea–día** y WAPE de **20.68 %**. Repetir la de siete días antes dio **9 640 viajes** y **7.07 %**, respectivamente. La ventaja es coherente con la diferencia observada entre días laborables y fines de semana. Con la referencia semanal, L1 tuvo el mayor MAE (18 406 viajes), mientras que L7 tuvo el mayor WAPE (9.14 %). El volumen y el error relativo responden a preguntas operativas distintas. La regresión agrupada queda como experimento posterior a estas referencias.

## 4. Arquitectura y ejecución Big Data

El CSV de afluencia ocupa **2 391 661 bytes (2.28 MiB)**. El modelo de salud recibe 94 observaciones. Para esta entrega, pandas y NumPy permiten auditar el cálculo con poco costo. La demostración de escalabilidad debe centrarse en el proceso que prepara esos agregados si llegan más años, más ciudades, estaciones o registros de validaciones. Una mayor cantidad de viajes en el archivo fuente no crea por sí sola más semanas independientes para el modelo sanitario.

| Etapa propuesta | Unidad, formato y herramienta | Control verificable |
|---|---|---|
| 1. Ingesta por lotes | Conservar el CSV de cada fuente sin modificar. Acompañarlo con URL, fecha de descarga, versión o commit, checksum, tamaño y esquema observado. | Si vuelve a entrar el mismo archivo, su identificador de contenido permite omitir el duplicado. Un corte corregido conserva identidad y fecha propias. |
| 2. Datos tipificados | Escribir Parquet con DuckDB o PyArrow. En movilidad, guardar fecha, número de línea, etiqueta original, afluencia con precisión preservada y versión. En salud, fecha de ingreso, entidad, casos y versión. | Comparar filas, claves, faltantes y sumas entre CSV y Parquet. Una clave repetida con dos valores distintos dentro del mismo corte debe quedar identificada para revisión. |
| 3. Agregación reproducible | Construir tablas de línea–día, red–día, ciudad–semana y características por origen. Unir salud con red–día por fecha y entidad cuando haya más de una ciudad. | Registrar líneas esperadas, días válidos y fecha de cierre. Reconciliar sumas antes y después de la unión. En este corte deben reaparecer 95 semanas y los dos totales documentados. |
| 4. Modelado por lotes | Guardar tabla de predicciones con origen, fecha objetivo, modelo, corte de entrenamiento, valor observado y versión de insumos. Calcular métricas desde esa misma tabla. | Repetir el lote y obtener las mismas claves y pronósticos dentro de tolerancia numérica. Versionar configuración, entorno, código y semillas de los métodos que utilicen azar. |
| 5. Entrega | Generar ambos HTML únicamente desde los agregados y resultados del mismo corte. El navegador requiere semanas y series por línea, aunque la ingesta futura contenga millones de filas. | Comparar los 95 cierres, totales y particiones del HTML con la tabla analítica. Publicar la nueva versión completa después de validar las salidas. |

**Particionamiento y lectura.** Para la copia actual basta un Parquet por tabla. Si el histórico crece, separar por fuente y particionar la tabla diaria por año. Añadir mes o ciudad cuando el tamaño y los filtros habituales lo justifiquen. Ordenar por fecha y línea dentro de cada archivo favorece las consultas de intervalos. Particionar por cada día y cada línea produciría muchos archivos diminutos. DuckDB permite proyectar solo las columnas necesarias y aplicar filtros durante la lectura. Una consulta típica de control agruparía por fecha y línea en los años examinados y devolvería solo las claves con más de un registro. [Apache Parquet](https://parquet.apache.org/docs/overview/) · [Lectura de Parquet con DuckDB](https://duckdb.org/docs/data/parquet) · [Particiones Hive](https://duckdb.org/docs/current/data/partitioning/hive_partitioning)

**Actualizaciones y correcciones.** Preparar un lote en una ubicación provisional, comprobar el contrato y publicar el manifiesto de la versión válida al final. En un reintento se reutiliza el identificador del corte. Si se corrige una fecha, recalcular su total diario y semanal y las filas posteriores afectadas por los rezagos y ventanas. Conservar tanto el corte originalmente disponible para evaluar pronósticos históricos como el revisado para descripción retrospectiva.

**Cuándo considerar streaming.** La fecha de un viaje y la frecuencia de publicación de un CSV son conceptos distintos. Con los archivos actuales corresponde una carga por lotes cuando llega un corte. Si en el futuro se incorporan validaciones individuales continuas, Spark Structured Streaming podría agregar eventos por tiempo de ocurrencia, deduplicar por identificador y recuperar el estado con checkpoints. La tolerancia a registros tardíos se fijaría después de medir sus retrasos. Las correcciones que excedan esa ventana entrarían por un reproceso por lotes. La fuente sanitaria conservaría su propia frecuencia de actualización. [Guía de Spark Structured Streaming](https://spark.apache.org/docs/latest/streaming/apis-on-dataframes-and-datasets.html)

**Experimento de escalabilidad pendiente.** Comparar pandas/CSV y DuckDB/Parquet con el mismo cálculo de totales semanales y el mismo filtro temporal. Medir tiempo de ingesta, tiempo de consulta, memoria máxima del proceso, bytes en disco y filas por segundo. Registrar hardware, versiones, estado de caché y mediana de tres repeticiones. Escalar primero con cortes históricos reales. Si faltan, generar volúmenes de 10× y 100× con identificadores de partición sintética independientes, conservando las claves dentro de cada réplica. Mantener esas réplicas exclusivamente en la prueba de rendimiento. Documentar resultados de integridad en cada tamaño y decidir si un motor distribuido aporta una mejora medible.

## 5. Validación, interpretación y entrega académica

### Barreras contra fuga de información

- **Fecha de corte.** Separar cronológicamente y mantener juntas todas las líneas de una misma fecha. Evaluar la salud sobre un calendario semanal regular. A cada origen le corresponden características anteriores o disponibles en ese instante y un objetivo posterior. Para H2, el cambio observado de la semana objetivo determina la etiqueta y queda fuera de las entradas.
- **Disponibilidad real.** Llevar fecha de publicación o snapshots de revisión. El CSV retrospectivo contiene fechas del fenómeno. Si falta la historia de publicación, denominar el ejercicio *backtesting retrospectivo*, declarar la disponibilidad supuesta y comparar un escenario con retraso adicional de una o dos semanas. El mismo problema afecta a la afluencia si solo se publica con retraso.
- **Selección dentro del desarrollo.** Ajustar imputación, escalamiento, hiperparámetros y umbrales de alerta en cada bloque de entrenamiento. Reservar la evaluación posterior para una única comparación acordada. Como los resultados de las últimas 24 semanas ya se inspeccionaron, cualquier variante diseñada a partir de sus errores requerirá un **nuevo corte sin inspeccionar** para su confirmación. Para horizontes más largos, separar los objetivos solapados con la frontera y fijar la separación según el horizonte y el retraso de publicación. [Validación temporal en scikit-learn](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html)
- **Interpretación y error.** Comparar la regresión con y sin movilidad en idénticas fechas. Examinar signo y variación del coeficiente entre bloques, residuos por fecha y autocorrelación de residuos. Para una comprobación futura de importancia, permutar por bloques temporales y medir el deterioro fuera de muestra, con cautela ante predictores correlacionados. Si se presentan intervalos para diferencias de MAE, remuestrear bloques de errores pareados y declarar su sensibilidad a la longitud de bloque. Con 24 semanas, la incertidumbre merece tanta visibilidad como el promedio.

### Plan aplicado para la siguiente entrega

| Orden | Trabajo propuesto | Evidencia de aceptación |
|---|---|---|
| 1. Cerrar calidad y procedencia | Parametrizar las rutas, proteger el dato original de L1, documentar la precisión de L4 y redactar el diccionario con unidad, clave y fecha de disponibilidad. | El inventario reproduce 54 376 filas, 17 227 nulos y 57 fracciones. Cada exclusión de la ventana tiene explicación y las sumas se reconcilian. |
| 2. Materializar el flujo | Implementar carga por lotes a Parquet, manifiesto por corte y comprobaciones automáticas de claves y completitud. | Dos ejecuciones con el mismo insumo generan los mismos conteos. Una corrección de prueba recalcula únicamente los agregados afectados y conserva la versión previa. |
| 3. Comparar los tres casos | Trasladar al flujo los bloques temporales de H1 y las referencias de H2/H3. Entrenar la logística y la regresión de demanda con límites acordes con la muestra. | Tabla por modelo y por bloque con fechas, número de pares, métricas, prevalencia o volumen según la tarea y errores típicos. |
| 4. Cerrar reproducción y defensa | Fijar dependencias, ejecutar el notebook desde un kernel limpio, regenerar ambos HTML y realizar la prueba de escala. | Una segunda ejecución desde un clon limpio reproduce el panel y las métricas. La entrega incluye salidas del notebook y mediciones de recursos con su configuración. |

**Secuencia para exponer en ESCOM.** Abrir con la pregunta y las unidades de observación. Mostrar cómo 54 376 filas terminan en 95 semanas, enseñar la matriz y comparar 2020 con 2021. Después superponer los modelos y detenerse en el error del 18 de julio. Contrastar la ventaja de 94 casos en prueba con la pérdida media de 398 en los bloques previos. Cerrar con H3 para mostrar un uso operativo que sí aprovecha el detalle línea–día y con una tabla de rendimiento que diferencie mediciones reales de escalamiento propuesto.

## Anexo. Cómo reproducir las comprobaciones adicionales

Los bloques se pueden ejecutar después de la celda de regresión de `metrobus_covid.ipynb`, desde la raíz del repositorio. El primero verifica las afirmaciones de calidad sobre el CSV histórico sin alterar sus valores. El segundo reproduce las referencias y la validación expansiva con las tablas del notebook.

```python
auditoria = viajes.assign(
    linea_id=viajes["linea"].str.extract(r"(\d+)", expand=False).astype(int)
).sort_values(["linea_id", "fecha"])
primer_dato = auditoria["fecha"].where(auditoria["afluencia"].notna()).groupby(
    auditoria["linea_id"]
).transform("min")
nulos = auditoria["afluencia"].isna()
fracciones = auditoria["afluencia"].notna() & auditoria["afluencia"].mod(1).ne(0)
print("Nulos totales / desde el primer dato:", nulos.sum(),
      (nulos & auditoria["fecha"].ge(primer_dato)).sum())
print("Claves fecha–línea repetidas:", auditoria.duplicated(["fecha", "linea_id"]).sum())
print("Fracciones por línea y año:")
print(auditoria.loc[fracciones].groupby(["linea_id", "anio"]).size())
```

En el segundo bloque, los cortes se expresan en **semanas objetivo**. Las fechas de validación son domingos de cierre.

```python
import numpy as np
import pandas as pd

def pronosticar_ols(ajuste, evaluacion, columnas):
    x = ajuste[columnas].assign(constante=1.0)
    beta = np.linalg.lstsq(x, ajuste["casos"], rcond=None)[0]
    return evaluacion[columnas].assign(constante=1.0).to_numpy() @ beta

errores_bloques = []
for corte in (46, 54, 62):
    ajuste = entrena.iloc[:corte]
    evaluacion = entrena.iloc[corte:corte + 8]
    assert len(evaluacion) == 8 and ajuste.index.max() < evaluacion.index.min()
    estimaciones = pd.DataFrame(index=evaluacion.index)
    estimaciones["Persistencia"] = evaluacion["casos_previos"]
    estimaciones["Historial"] = pronosticar_ols(ajuste, evaluacion, ["casos_previos"])
    estimaciones["Historial y viajes"] = pronosticar_ols(
        ajuste, evaluacion, ["casos_previos", "millones_viajes_previos"]
    )
    absolutos = estimaciones.sub(evaluacion["casos"], axis=0).abs()
    errores_bloques.append(absolutos)
    print(evaluacion.index[[0, -1]].date, absolutos.mean().round(2).to_dict())
print("MAE de desarrollo", pd.concat(errores_bloques).mean().round(2))

# H2. El antecedente de dirección usa dos semanas previas a la fecha objetivo.
casos = semana["casos"].asfreq("W-SUN")
diferencia = casos.diff()
direcciones = pd.concat(
    [diferencia.rename("real"), diferencia.shift(1).rename("previa")], axis=1
).loc[prueba.index].dropna()
print(pd.crosstab(direcciones["real"] > 0, direcciones["previa"] > 0,
                  rownames=["Subió"], colnames=["Se anticipó alza"]))

# H3. Un pronóstico por fecha y línea, con historia observada de días anteriores.
dias_objetivo = lineas.loc[prueba.index.min() - pd.Timedelta(days=6):prueba.index.max()]
for rezago in (1, 7):
    referencia = lineas.shift(rezago, freq="D").reindex(dias_objetivo.index)
    assert dias_objetivo.notna().all().all() and referencia.notna().all().all()
    absolutos = (referencia - dias_objetivo).abs()
    print("Rezago", rezago, "MAE", absolutos.to_numpy().mean(),
          "WAPE (%)", 100 * absolutos.to_numpy().sum() / dias_objetivo.to_numpy().sum())
```

Los números del informe se recalcularon con los CSV del commit citado. El anexo documenta su reproducción con las estructuras de pandas del proyecto. Su ejecución en un kernel limpio y las mediciones de infraestructura forman parte de la siguiente entrega.
