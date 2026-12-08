# Big-Data

## Metrobús y COVID-19 en la Ciudad de México

Estudio de la afluencia de las siete líneas y los casos confirmados atendidos en unidades médicas de la CDMX. El cruce diario abarca del 2 de marzo de 2020 al 31 de diciembre de 2021. Las sumas semanales, las correlaciones y la regresión utilizan semanas completas de lunes a domingo.

**[Descargar el proyecto en ZIP](https://github.com/UlisesACC/Big-Data/archive/refs/heads/main.zip)**. Descomprime la carpeta y abre `presentacion.html` en el navegador. El botón **Abrir dashboard** lleva a `dashboard.html`. Ambos HTML incorporan los datos y funcionan sin conexión. Mantén los dos archivos en la misma carpeta para navegar entre ellos.

| Archivo | Contenido |
|---|---|
| [Informe de Ciencia de Datos para ESCOM](REPORTE_CIENCIA_DE_DATOS.md) | Auditoría de las fuentes, evaluación por bloques, tres casos de uso y plan de ejecución Big Data. |
| [Capturas y conciliación de la interfaz](docs/verificacion_web.md) | Auditoría de escritorio y celular, comprobación de filtros y correspondencia entre cifras y evidencias. |
| [Presentación](presentacion.html) | Diecinueve diapositivas sobre las prácticas de Big Data, el estudio original y los resultados de H1–H3. Navegación mediante el índice, los botones o las flechas del teclado. |
| [Dashboard](dashboard.html) | Siete KPIs filtrables, correlaciones, pronósticos, refuerzos, errores, calidad, benchmark y estado del clúster. Incluye descargas CSV. |
| [Notebook](metrobus_covid.ipynb) | Limpieza, cobertura, estadística descriptiva, correlaciones, evaluación cronológica de la regresión y generación de los HTML. |
| [EDA inicial](01_eda_historico.ipynb) | Exploración histórica de la afluencia. |

Para reproducir el estudio, abre el notebook con Jupyter desde la raíz del repositorio y ejecuta las celdas en orden con Python, pandas, NumPy y Matplotlib. La última celda combina los resultados con las plantillas, el estilo y el código de [web/](web/) y regenera ambos HTML.

La [serie de salud](datos/covid19_cdmx.csv) conserva la fecha y la columna Ciudad de México de la [serie de confirmados de MexiCOVID19](https://github.com/mexicovid19/Mexico-datos/blob/a31057626f6a82e79f1070c5d45267d0d5eed602/datos_abiertos/series_de_tiempo/nuevos/covid19_mex_confirmados.csv). Los viajes y los casos son conteos agregados de fuentes independientes.

## Reproducir desde un clon limpio

El corte real contiene **54 376 registros línea–día de afluencia y 708 registros de salud**. Los diez reportes vinculan cada cifra con código y evidencia. Para la entrega de ESCOM, comience por el [informe final](REPORTE_CIENCIA_DE_DATOS.md), el [mapa del programa](docs/mapa_programa.md) y la [bitácora de las seis fases](docs/verificacion.md).

### 1. Preparar el entorno

Se probó con Python 3.12 y Java 21 de 64 bits. Para el ensayo en contenedores se necesita Docker con Compose v2. En Windows puede usar WSL2 con Docker Desktop y la integración de su distribución habilitada. En Git Bash también puede preparar el entorno Python con el lanzador de Windows.

```bash
git clone https://github.com/UlisesACC/Big-Data.git
cd Big-Data
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
java -version
python -m pytest -q
```

En Git Bash de Windows sustituya la creación y activación por `py -3.12 -m venv .venv` y `source .venv/Scripts/activate`. En PowerShell use `.\.venv\Scripts\Activate.ps1`. Los ejemplos siguientes se ejecutan desde la raíz con el entorno activado. El modo de clúster con procesos independientes y la certificación completa se ensayaron en Linux.

### 2. Perfilar el corte y consultar Parquet

```bash
python -m src.datos
python -m src.perfil
python -m src.etl
python -m src.benchmark
```

Las tablas y el manifiesto quedan en `build/lago`. Los resultados del benchmark van a `build/resultados/benchmark`. Los 10× y 100× son datos sintéticos para medir recursos. Para descargar un corte nuevo desde CKAN use `python -m src.etl --descargar --lago build/oficial/lago`. Para reproducir las conclusiones publicadas se utilizan los CSV incluidos en Git. [Método y mediciones](practicas/10_benchmark/README.md)

### 3. Ejecutar notebooks y Spark

```bash
python -m src.cuadernos 01_eda_historico.ipynb metrobus_covid.ipynb
python -m src.spark_job
python -m src.cuadernos practicas/09_motor_unificado/09_spark_sql.ipynb
python -m src.cluster compose
```

El estudio regenera `presentacion.html` y `dashboard.html`. El primero enlaza al segundo. Para ejecutar sin Docker el ensayo de master y dos workers en JVM independientes use `python -m src.cluster local`. Cada modo genera `build/resultados/cluster.json`. Para trabajar celda a celda puede abrir `python -m jupyterlab`. [Arquitectura](docs/arquitectura.md) · [Prueba de Docker ejecutada](practicas/03_cluster_nube/README.md)

### 4. Estimar H1, H2 y H3

```bash
python -m src.modelos
python -m src.diagnostico
python -m src.sentimiento
```

Los pronósticos por fecha, intervalos, matrices, errores por línea y sugerencias de refuerzo se guardan en `build/resultados`. La primera descarga del corpus externo necesita red. Para reutilizar su copia local use `python -m src.sentimiento --zip build/resultados/sentimiento/uci.zip`. El resumen con Qwen requiere un servidor local y pesos separados. [Práctica bayesiana](practicas/05_bayesiano/README.md) · [Analítica empresarial](practicas/07_analitica_empresarial/README.md) · [Instrucciones de inferencia experimental](docs/llm.md)

### 5. Abrir el tablero y reproducir los KPI

```bash
python -m src.kpis
python -m streamlit run src/tablero.py
```

Abra la dirección local que indique Streamlit. Seleccione un periodo y una línea para ver siete indicadores y descargar los datos. Los casos siguen refiriéndose a toda la CDMX. Puede cambiar la ruta del lago con `METROBUS_LAGO` y la de los pronósticos con `METROBUS_MODELOS`. [Definiciones de los indicadores](practicas/08_narrativa_kpis/README.md)

### 6. Repetir una fase completa

Desde un clon con su historial Git, `python -m src.verificar --fase 6` crea un checkout temporal y ejecuta las seis etapas acumuladas. Los registros quedan en `build/verificacion/fase_6`. Para repetir una etapa intermedia cambie el número de 1 a 5. Para incluir la inferencia experimental ya iniciada y reutilizar la descarga de UCI:

```bash
python -m src.verificar --fase 6 --zip-uci build/resultados/sentimiento/uci.zip --llm http://127.0.0.1:18989/v1/chat/completions
```

El verificador utiliza por defecto el clúster de procesos independientes. Añada `--cluster compose` para repetir el ensayo con contenedores. Los resultados científicos son reproducibles con el corte fijado. Tiempo y memoria dependen del equipo. [Bitácora](docs/verificacion.md) · [Licencia del código](LICENSE) · [Atribuciones de datos](practicas/01_gobierno/README.md)
