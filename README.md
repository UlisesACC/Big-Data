# Big-Data

## Metrobús y COVID-19 en la Ciudad de México

Estudio de la afluencia de las siete líneas y los casos confirmados atendidos en unidades médicas de la CDMX. El cruce diario abarca del 2 de marzo de 2020 al 31 de diciembre de 2021. Las sumas semanales, las correlaciones y la regresión utilizan semanas completas de lunes a domingo.

**[Descargar el proyecto en ZIP](https://github.com/UlisesACC/Big-Data/archive/refs/heads/main.zip)**. Descomprime la carpeta y abre `presentacion.html` en el navegador. El botón **Abrir dashboard** lleva a `dashboard.html`. Ambos HTML incorporan los datos y funcionan sin conexión. Mantén los dos archivos en la misma carpeta para navegar entre ellos.

| Archivo | Contenido |
|---|---|
| [Informe de Ciencia de Datos para ESCOM](REPORTE_CIENCIA_DE_DATOS.md) | Auditoría de las fuentes, evaluación por bloques, tres casos de uso y plan de ejecución Big Data. |
| [Presentación](presentacion.html) | Ocho secciones con cobertura, líneas, series, matriz, desfases, regresión e interpretación. Navegación mediante el índice, los botones o las flechas del teclado. |
| [Dashboard](dashboard.html) | Filtros de semanas y línea, Pearson y Spearman, cambios semanales, comparación con casos posteriores y descarga del intervalo en CSV. |
| [Notebook](metrobus_covid.ipynb) | Limpieza, cobertura, estadística descriptiva, correlaciones, evaluación cronológica de la regresión y generación de los HTML. |
| [EDA inicial](main-code%20%281%29.ipynb) | Exploración histórica de la afluencia. |

Para reproducir el estudio, abre el notebook con Jupyter desde la raíz del repositorio y ejecuta las celdas en orden con Python, pandas, NumPy y Matplotlib. La última celda combina los resultados con las plantillas, el estilo y el código de [web/](web/) y regenera ambos HTML.

La [serie de salud](datos/covid19_cdmx.csv) conserva la fecha y la columna Ciudad de México de la [serie de confirmados de MexiCOVID19](https://github.com/mexicovid19/Mexico-datos/blob/a31057626f6a82e79f1070c5d45267d0d5eed602/datos_abiertos/series_de_tiempo/nuevos/covid19_mex_confirmados.csv). Los viajes y los casos son conteos agregados de fuentes independientes.
