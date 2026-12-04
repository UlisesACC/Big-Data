# 09 · Notebook, PySpark y Spark SQL

## Objetivo

Verificar si dos interfaces del motor Spark y pandas producen resultados equivalentes al conservar calendario, precisión y granularidad.

## Método

Ejecute `python -m src.etl` y `python -m src.cuadernos practicas/09_motor_unificado/09_spark_sql.ipynb` desde la raíz, o abra el notebook en JupyterLab. El notebook genera o reutiliza el corte, crea una sesión PySpark y registra dos vistas a partir de Parquet. Spark SQL suma viajes por fecha antes de unir casos. La comparación con pandas revisa cada domingo, y la de RDD con pandas cada clave de línea–semana. El notebook guarda las salidas. [Notebook ejecutado](09_spark_sql.ipynb) · [Funciones compartidas](../../src/spark_job.py)

## Resultados

La salida registra Spark 4.0.1 en `local[2]`, 95 semanas iguales, 665 claves iguales, 473 139 585 viajes y 1 145 931 casos. El primer domingo es el 8 de marzo de 2020, con 8 773 966 viajes y 17 casos. Agrupar salud después de una unión directa contra siete líneas habría multiplicado los conteos de ciudad. El cálculo separado evita esa duplicación.

## Límites

La comparación recoge los resultados agregados en el driver para verificarlos porque son pequeños. Con agregaciones grandes convendría un anti-join distribuido por clave, controles de sumas y una muestra de diferencias. El modo de dos hilos permite enseñar SQL y RDD. La pérdida de un worker se demuestra en la [práctica de clúster](../03_cluster_nube/README.md).
