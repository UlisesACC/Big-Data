# Verificación de la presentación y el dashboard

El notebook genera ambos documentos con las evidencias del corte congelado. Cada HTML incorpora los datos, estilos y gráficos. Los botones entre ambas vistas funcionan desde una carpeta local. Los vínculos a archivos de práctica necesitan el clon y los vínculos a fuentes externas y CI requieren conexión.

## Cifra en pantalla → archivo → coincidencia

El [registro completo en CSV](web/conciliacion.csv) contiene **9,851 comparaciones** del navegador. Registra la cifra con el formato de la interfaz, el archivo o cálculo de referencia, el valor sin redondear y el resultado. Las filas paginadas se contrastaron también mediante la descarga completa de su tabla. Los separadores y la precisión de presentación corresponden a es-MX. Se comprobó el valor dentro de media unidad del último decimal mostrado.

| Medida | Cifra en pantalla | Archivo de evidencia o cálculo | Coincide |
|---|---:|---|---|
| Semanas | 95 | [kpis.json](../practicas/08_narrativa_kpis/evidencia/kpis.json) | Sí |
| Viajes de red | 473,139,585 | [kpis.json](../practicas/08_narrativa_kpis/evidencia/kpis.json) | Sí |
| Casos de ciudad | 1,145,931 | [kpis.json](../practicas/08_narrativa_kpis/evidencia/kpis.json) | Sí |
| Afluencias faltantes (%) | 31.68 | [perfil.json](../practicas/02_principios/evidencia/perfil.json) | Sí |
| Fracciones de L4 | 57 | [perfil.json](../practicas/02_principios/evidencia/perfil.json) | Sí |
| Claves repetidas | 0 | [perfil.json](../practicas/02_principios/evidencia/perfil.json) | Sí |
| Coeficiente de viajes H1 | -215.34 | [bayes_coef.csv](../practicas/05_bayesiano/evidencia/bayes_coef.csv) | Sí |
| Límite creíble inferior | -861.77 | [bayes_coef.csv](../practicas/05_bayesiano/evidencia/bayes_coef.csv) | Sí |
| Límite creíble superior | 431.10 | [bayes_coef.csv](../practicas/05_bayesiano/evidencia/bayes_coef.csv) | Sí |
| MAE bayesiano | 2,105.27 | [h1_bayes.csv](../practicas/05_bayesiano/evidencia/h1_bayes.csv) | Sí |
| F1 Naive Bayes | 0.364 | [h2.csv](../practicas/05_bayesiano/evidencia/h2.csv) | Sí |
| F1 dirección previa | 0.571 | [h2.csv](../practicas/05_bayesiano/evidencia/h2.csv) | Sí |
| WAPE de la referencia semanal (%) | 7.07 | [h3.csv](../practicas/07_analitica_empresarial/evidencia/h3.csv) | Sí |
| Días con revisión | 167 | [regla.json](../practicas/07_analitica_empresarial/evidencia/regla.json) | Sí |
| L1, viajes observados el 24 de diciembre | 194,799 | [mayores_errores.csv](../practicas/07_analitica_empresarial/evidencia/mayores_errores.csv) | Sí |
| Macro-F1 IMDb | 0.730 | [sentimiento.json](../practicas/06_sentimiento/evidencia/sentimiento.json) | Sí |
| Totales reconciliados | 665 | [compose_final.json](../practicas/03_cluster_nube/evidencia/compose_final.json) | Sí |
| Pruebas en la certificación anterior | 9 | [clon_limpio.json](../docs/evidencia/clon_limpio.json) | Sí |

## Inspección visual y funcional

| Versión | Escritorio, 1366 × 800 | Celular, 390 × 800 |
|---|---|---|
| Antes | [Capturas originales](web/antes-1366.zip) | [Capturas originales](web/antes-390.zip) |
| Después | [Capturas finales](web/despues-1366.zip) | [Capturas finales y foco de teclado](web/despues-390.zip) |

Cada ZIP contiene imágenes WebP sin pérdida y el inventario de páginas, anchos y errores de consola. Se fotografió la diapositiva completa o el bloque completo, incluidos los contenidos que requieren desplazamiento vertical. El original tenía ocho diapositivas y cinco bloques de dashboard. En el teléfono la matriz ampliaba el documento hasta 545 px. La versión final contiene diecinueve diapositivas y once bloques del dashboard, incluido el filtro. Se revisaron las sesenta capturas finales de contenido en Chromium con la red desactivada. No se registraron errores de consola ni excepciones de página. El documento respetó el ancho de ambas ventanas. Las tablas anchas permiten desplazamiento dentro de su contenedor.

Se probaron la flecha de avance, el índice, el foco visible por tabulación, los CSV, las tres escalas de benchmark, las siete líneas más la red, Pearson y Spearman, niveles y cambios y los cuatro desfases. La comparación de KPIs incluyó periodos anteriores, parciales y dentro de la prueba. Antes de la reforma pasaron nueve pruebas de pytest. Después pasaron diez, incluida la que protege las secciones obligatorias y la advertencia al interpretar el MAE.

Para regenerar desde la raíz:

```bash
python -m src.cuadernos metrobus_covid.ipynb
python -m pytest -q
```
