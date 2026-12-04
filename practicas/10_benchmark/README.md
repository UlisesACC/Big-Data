# 10 · Benchmark reproducible de tres motores

## Objetivo

Comparar la latencia de un proceso nuevo, su memoria y el espacio de los datos de entrada al calcular el mismo agregado verificable.

## Método

Ejecute `python -m src.etl` y `python -m src.benchmark`. Para cada réplica y línea se cuentan filas, valores válidos y la suma en unidades de una cienmilésima de viaje. Se acepta una medición solo si la firma de los resultados ordenados coincide con la de las demás ejecuciones. Pandas consume CSV una réplica a la vez. DuckDB y Spark leen los mismos Parquet Zstandard con particiones por réplica. La proyección de entrada consta de fecha, línea y afluencia. Las 27 ejecuciones corresponden a tres motores, tres escalas y tres procesos por combinación. La generación de réplicas se realiza fuera del cronómetro.

El tiempo de pared incluye iniciar Python, importar los módulos comunes, abrir archivos, agregar y, en Spark, iniciar y cerrar la JVM. La memoria es el máximo muestreado de la suma de RSS del proceso y sus hijos, cada 0.05 s. Los bytes corresponden a archivos de datos proyectados, sin contar logs ni el original con columnas auxiliares. La mediana se calcula por recurso. [Código](../../src/benchmark.py) · [27 mediciones y firmas](evidencia/repeticiones.csv)

## Resultados

En cada columna de motor se presentan **segundos / MiB de RSS pico**. Los dos últimos campos son bytes en disco. La escala 1× corresponde al corte real. Las dos demás repiten su contenido con una clave independiente.

| Escala y filas | pandas / CSV | DuckDB / Parquet | Spark / Parquet | CSV, bytes | Parquet, bytes |
|---|---:|---:|---:|---:|---:|
| 1× · 54 376 | 0.507 / 153.1 | 0.558 / 175.5 | 8.589 / 650.2 | 1 195 019 | 331 055 |
| 10× sintético · 543 760 | 0.609 / 156.3 | 0.661 / 180.4 | 8.897 / 718.2 | 11 950 190 | 3 310 550 |
| 100× sintético · 5 437 600 | 2.126 / 162.3 | 2.393 / 182.5 | 10.196 / 961.5 | 119 501 900 | 33 105 500 |

El equipo registró un AMD EPYC 9V74, nueve procesadores lógicos visibles, 10 451 402 752 bytes de RAM, Linux x86-64, Python 3.12.16 y Java 21. DuckDB usó dos hilos y Spark, `local[2]`. Todos los motores coincidieron por escala. En este ensayo la opción más rápida fue pandas y la menor huella en disco correspondió a Parquet. [Hardware y versiones](evidencia/hardware.json) · [Medianas sin redondear](evidencia/medianas.csv)

## Límites

Las réplicas comparten la distribución del original, sin introducir usuarios, contagios ni observaciones independientes. La caché del sistema operativo quedó sin vaciar, el orden de motores fue fijo y la suma de RSS puede contar páginas compartidas más de una vez. El protocolo mide una consulta completa con arranque y una disposición particular de archivos. Un servicio SQL residente, otra consulta o varios nodos necesitarían un ensayo propio.
