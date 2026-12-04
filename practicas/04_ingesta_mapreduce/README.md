# 04 · Ingesta, ETL y MapReduce

## Objetivo

Convertir dos CSV en tablas consultables con trazabilidad y reconciliar una agregación distribuida con un cálculo independiente.

## Método

Desde la raíz:

```bash
python -m src.etl
python -m src.spark_job
python -m pytest -q tests/test_etl.py
```

El ETL valida las claves, preserva la etiqueta y el literal de afluencia, estima la escala decimal a partir del archivo y escribe Parquet con Zstandard. DuckDB exige siete líneas válidas por día y siete días pareados con salud antes de sumar por domingo. Las huellas de las fuentes y del código identifican la versión. Se escribe primero en un directorio temporal y se publica `actual.json` con reemplazo atómico. El manifiesto registra filas, bytes y SHA-256 de entradas y salidas. [ETL](../../src/etl.py) · [Manifiesto del corte analizado](evidencia/corte.json)

La actualización opcional usa `python -m src.etl --descargar --lago build/oficial/lago`. Consulta `resource_show` y `package_show` de CKAN para resolver la URL y comprobar la licencia. Descarga por bloques desde el dominio del proveedor y guarda fuente, fecha y checksum en `build/oficial/descargas`. El archivo local congelado sigue disponible para repetir el estudio. La API estructurada evita recorrer páginas HTML. Si solo hubiera un sitio web, el rastreo descubriría URLs, el parser interpretaría su estructura y el scraping extraería campos sujetos a los términos de esa fuente. [Ficha del recurso simple](https://datos.cdmx.gob.mx/dataset/afluencia-diaria-de-metrobus-cdmx) · [Comprobante de la descarga efectuada](evidencia/descarga.json)

El RDD mapea cada línea–día al par `((domingo, linea_id), (viajes, 1))`. `reduceByKey` combina sumas y número de días. El driver conserva semanas con siete líneas completas, compara todas las claves con pandas y escribe el CSV detallado. [Job](../../src/spark_job.py)

## Resultados

El corte congelado produjo 54 376 filas en movilidad, 708 en salud y 95 semanas. El Parquet de movilidad con literal y decimal ocupa 552 397 bytes. MapReduce devolvió 665 grupos y 473 139 585 viajes. La suma de todas las líneas de la primera semana es 8 773 966. La descarga oficial consultada omitía la columna auxiliar `_id`. Al ordenar por fecha y línea, coincidieron las 54 376 claves y todos los literales de afluencia. Los hashes de los archivos sí difieren. Esta distinción permite auditar el contenido aunque cambie la presentación del CSV. [Conciliación entre las fuentes](evidencia/comparacion_cortes.json) [Totales por línea y semana](evidencia/mapreduce.csv) · [Control de conciliación](evidencia/mapreduce.json)

## Límites

Con este tamaño es viable recalcular un corte completo. A mayor escala se propondrían particiones temporales y reproceso de las semanas afectadas por correcciones. El clúster docente usa un montaje local compartido. HDFS introduciría bloques, DataNodes y replicación entre equipos; esa instalación queda fuera del ensayo ejecutado.
