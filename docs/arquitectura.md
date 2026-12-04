# Arquitectura y linaje

El calendario analítico se construye con fechas de ocurrencia. El dominio sanitario tiene una fila por fecha y ciudad. El dominio de movilidad tiene siete filas por fecha. Para sumar casos se une la **red diaria** con la **ciudad diaria**. Las predicciones de demanda conservan el detalle línea–día.

```mermaid
flowchart TD
    M["CSV de movilidad congelado"] --> E["ETL y control de claves"]
    C["Portal CKAN"] --> D["Descarga versionada"]
    D --> E
    H["CSV de casos CDMX"] --> E
    E --> P["Parquet y manifiesto"]
    P --> W["DuckDB: semana completa"]
    P --> S["Spark SQL"]
    M --> R["RDD por línea y semana"]
    M --> F["Panel pandas y rezagos"]
    H --> F
    W --> T["Streamlit"]
    F --> V["Validación H1, H2 y H3"]
    V --> T
    V --> L["Regla de refuerzo y narrativa"]
    F --> K["Conciliación por clave"]
    R --> K
    S --> K
```

| Capa | Unidad, clave y almacenamiento | Control y consumo |
|---|---|---|
| Ingesta | Originales en Git y descargas opcionales cuyo nombre contiene el SHA-256. El ZIP auxiliar UCI mantiene su propio checksum. | Se distingue la fecha del fenómeno, el instante de descarga y la marca de actualización de CKAN. Las condiciones del proveedor se registran antes de procesar. |
| Curada | `build/lago/<version>/movilidad.parquet` con clave fecha–línea y `salud.parquet` con clave fecha. Compresión Zstandard y precisión decimal. | Validaciones de dominio y duplicados. El manifiesto conserva conteos y hashes. El puntero `actual.json` se publica después de escribir todo el corte. |
| Analítica | `semanas.parquet` usa domingos y datos completos. Las métricas, pronósticos y decisiones se generan en `build/resultados`. | Los modelos usan los CSV congelados y el panel pandas. DuckDB y Spark verifican las unidades comunes. Streamlit compara los hashes antes de combinar indicadores de un modelo con el lago. |
| Presentación | El notebook guarda las series semanales en ambos HTML autónomos. Streamlit consulta Parquet y ofrece filtros por periodo/línea. | Se contrasta cada panel con las fuentes. Las opiniones UCI y el escalamiento sintético quedan fuera del cruce sanitario. |

**Lotes y recuperación.** Para los archivos actuales se publica una tabla Parquet por dominio y corte. El ETL identifica una ejecución por entradas y código. Se puede repetir una versión y volver a consultar la anterior. En el ensayo distribuido, el linaje de los RDD permite volver a computar las particiones tras perder un ejecutor. Las máquinas comparten un sistema de archivos. [ETL](../src/etl.py) · [Ensayo de fallo](../practicas/03_cluster_nube/README.md)

**Cómo crecer.** Si llegan más años o sistemas de transporte, se pueden particionar los hechos por sistema y año/mes cuando el tamaño por archivo lo justifique. Evitar particiones por fecha y línea que dejen archivos diminutos. Compactar lotes y empujar proyecciones y filtros al lector columnar. En almacenamiento de objetos conviene publicar el manifiesto con una operación condicional y usar un catálogo transaccional para coordinar escritores. En HDFS se separarían los nodos de cómputo y la política de réplica. Estas extensiones son propuestas de diseño.

**Llegadas continuas.** Si existiera un flujo autorizado de validaciones por viaje, Structured Streaming podría deduplicar por identificador de evento, agregar por tiempo del evento y guardar checkpoints. El retraso admisible se fijaría midiendo demoras reales de publicación; las correcciones más tardías entrarían por lotes. Los proveedores del estudio entregan cortes y el pipeline implementado funciona por lotes.
