# 01 · Gobierno de datos

## Objetivo

Hacer rastreable cada cifra del estudio y distinguir un valor ausente, una anomalía de origen y un cero observado.

## Método

El responsable del corte conserva los CSV, su procedencia y su SHA-256. El integrador valida el dominio y la unicidad antes de publicar Parquet. El analista trabaja con una versión identificable y registra filtros, pronósticos y supuestos de disponibilidad. Al recibir una corrección se conserva el corte anterior y se recalculan sus derivados en una versión nueva. Ejecute `python -m src.perfil` y `python -m pytest -q tests/test_datos.py tests/test_etl.py` desde la raíz. [Linaje del proyecto](../../docs/arquitectura.md) · [Manifiesto](../04_ingesta_mapreduce/evidencia/corte.json)

En el montaje Docker, los workers leen una copia de entrada de solo lectura y el proceso escribe en el directorio de resultados. La consola del master se publica en la interfaz local. Los perfiles propuestos para un almacén multiusuario separan lectura docente, publicación del responsable del corte y revisión analítica.

### Diccionario

| Tabla y campo | Tipo y unidad | Clave, significado y control |
|---|---|---|
| Movilidad · `_id` | Entero | Identificador del archivo publicado. La clave analítica es fecha más línea normalizada. |
| Movilidad · `fecha` | Fecha ISO, día local | Día al que se refiere el conteo. Se exige una fecha válida. |
| Movilidad · `anio`, `mes` | Entero y texto en español | Año y nombre de mes declarados. En los cálculos de calendario se usa `fecha`. |
| Movilidad · `linea` | Texto | Etiqueta de origen. Se conserva en `etiqueta_original` y se extrae `linea_id` de 1 a 7. |
| Movilidad · `afluencia` | Viajes declarados por línea y día | `NaN` o campo vacío son ausencias. La capa curada guarda el texto literal en `afluencia_original` y el valor numérico en decimal. |
| Salud · `Fecha` | Fecha ISO, día local | Fecha de ingreso a la unidad médica. Clave única de esta serie de ciudad. |
| Salud · `Ciudad de México` | Entero, casos por día | Confirmados asignados a unidades médicas de CDMX. El Parquet usa `casos`. Se admiten ceros y se rechazan negativos. |
| Semanal · `domingo`, `viajes`, `casos` | Fecha, viajes y casos | Una observación por semana completa de ciudad. Los siete días deben tener salud y las siete líneas válidas. |
| Pronósticos · `fecha`, `linea_id`, `prediccion` | Fecha objetivo, línea y viajes | Clave del pronóstico H3. `real` se incorpora para evaluar después de la fecha pronosticada. |

## Resultados

Las 21 formas registradas de escribir línea se reducen a siete identificadores, con cero claves fecha–línea duplicadas. Los 17 227 valores ausentes anteceden al primer dato válido de cada línea. Para L7, por ejemplo, hay 4 663 ausencias y el primer registro válido es del 2 de mayo de 2018. Rellenar con cero introduciría miles de días artificiales de servicio sin viajes. El histórico conserva 3 032 667 viajes de L1 el 26 de julio de 2005 y las 57 fracciones de L4. El valor literal `32045.00407` llega intacto a Parquet. [Perfil por línea](evidencia/perfil_lineas.csv) · [Prueba de conservación](../../tests/test_etl.py)

## Límites y uso ético

Las unidades son viajes y registros sanitarios agregados. Una persona puede viajar varias veces. El conteo sanitario está asignado a la unidad médica y la fuente carece del medio de transporte individual. Las diferencias entre líneas no identifican exposición individual ni justifican atribuir contagios a pasajeros, rutas o barrios. Los cambios de pruebas diagnósticas, movilidad general, calendario y atención médica pueden influir en las series. La reproducción solo requiere agregados públicos. El módulo de lenguaje recibe dos métricas y las procesa localmente.

| Material | Atribución y condiciones |
|---|---|
| Afluencia | Gobierno de la Ciudad de México, Secretaría de Movilidad, recurso de afluencia diaria simple. La ficha CKAN declara CC BY 4.0. Conservar atribución, vínculo e indicación de las transformaciones. [Ficha](https://datos.cdmx.gob.mx/dataset/afluencia-diaria-de-metrobus-cdmx) · [Registro descargado](../04_ingesta_mapreduce/evidencia/descarga.json) |
| Serie sanitaria derivada | Proyecto MexiCOVID19, equipo autoral identificado en el aviso MIT del repositorio de origen. Derivación local de dos columnas. [Aviso original](../../datos/LICENCIA-Mexico-datos.md) · [Procesamiento de origen](https://github.com/mexicovid19/Mexico-datos/blob/a31057626f6a82e79f1070c5d45267d0d5eed602/codigo/parsers.py) |
| Código original de esta entrega | Ulises Abdiel Cabello Cardenas y colaboradores, licencia MIT. [LICENSE](../../LICENSE) |
| Reseñas auxiliares | Kotzias y colaboradores, UCI, CC BY 4.0. La práctica documenta los cambios de tokenización y deduplicación. [Práctica de sentimiento](../06_sentimiento/README.md) |
