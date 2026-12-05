# 03 · Clúster, nube y tolerancia a fallos

## Objetivo

Comprobar si Spark termina una agregación cuando desaparece un worker que ya tiene una tarea asignada.

## Método

Desde la raíz, ejecute `python -m src.cluster compose` con Docker y Compose v2 activos. El programa construye la imagen, inicia un master y dos workers de un núcleo, espera a que ambos ejecutores tengan tareas activas y detiene `worker-b` durante el job. Al terminar compara cada resultado con pandas y cierra los contenedores del ensayo. Para repetir con procesos JVM en una sola máquina se usa `python -m src.cluster local`. El modo `local[2]` del notebook utiliza dos hilos y es otro modo de ejecución. [Compose](../../docker/compose.yaml) · [Controlador](../../src/cluster.py) · [Workflow](../../.github/workflows/cluster-docente.yml)

## Resultados

La corrida de Compose registró los ejecutores 1 y 0 con tareas antes del fallo y un ejecutor activo después. El job terminó y coincidieron los 665 totales línea–semana y los 473 139 585 viajes. El ensayo con procesos independientes también terminó con un ejecutor. Las comprobaciones esperan tareas activas, de modo que detener un servicio ocioso no satisface el ejercicio. [Evidencia Docker](evidencia/compose.json) · [Ejecución en GitHub Actions](https://github.com/UlisesACC/Big-Data/actions/runs/47256902053) · [Evidencia con JVM independientes](evidencia/standalone.json)

| Decisión | Servidores en las instalaciones | Nube |
|---|---|---|
| Capacidad y coste | Equipo reservado, ampliación física, coste de operación propio. | Capacidad bajo demanda, facturación por cómputo, almacenamiento y tráfico. |
| Ejecución y control | El laboratorio administra SO, JVM, redes y copias. Compose reproduce una topología en un host. | En IaaS se administran las máquinas. Un servicio administrado de Spark delega parte de la operación. |
| Almacenamiento | Volumen local compartido en la práctica. HDFS con réplicas requeriría nodos y discos independientes. | Almacenamiento de objetos versionado y workers efímeros. La región y permisos afectan la ubicación y el acceso. |
| Disponibilidad | La tolerancia al fallo físico requiere más de un host y procedimientos de recuperación. | Pueden usarse varias zonas y sustituir workers. La disponibilidad depende de la configuración del controlador y del almacenamiento. |

La repetición del workflow después de incorporar el CSV de salida de MapReduce volvió a verificar las mismas 665 claves al perder un ejecutor. [Segunda corrida y registro del job](evidencia/compose_repeticion.json)

La versión final con detección de pérdida por latidos también terminó en Docker. Dos ejecutores tenían tareas al principio y uno seguía activo al terminar. Se conciliaron los 665 totales individuales. [Registro del clúster final](evidencia/compose_final.json) · [Corrida de GitHub Actions](https://github.com/UlisesACC/Big-Data/actions/runs/47401313478)

## Límites

El ejercicio cubre pérdida de un worker durante procesamiento. El master y el volumen compartido son puntos únicos de fallo. Las alternativas de nube pública, privada o híbrida son opciones de diseño. El runner alojado ejecutó Compose en un host; no se desplegó un clúster administrado multizona.
