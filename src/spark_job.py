"""Totales línea–semana con RDD/MapReduce y contraste con Spark SQL y pandas."""
import argparse
import csv
from datetime import date, timedelta
from decimal import Decimal
import os
from pathlib import Path
import re
import sys
import time
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from pyspark.sql import SparkSession
from src.datos import RAIZ, MOVILIDAD, FIN, INICIO, cargar, panel, guardar_json


def sesion(master="local[2]", app="Metrobus ESCOM"):
    host = os.environ.get("SPARK_DRIVER_HOST", "127.0.0.1")
    if master.startswith("local") or host == "127.0.0.1":
        os.environ.setdefault("SPARK_LOCAL_IP", "127.0.0.1")
    os.environ["PYSPARK_PYTHON"] = sys.executable
    return (SparkSession.builder.master(master).appName(app)
            .config("spark.driver.host", host).config("spark.driver.bindAddress", "0.0.0.0" if host != "127.0.0.1" else host)
            .config("spark.ui.port", "4050").config("spark.executor.memory", "512m")
            .config("spark.executor.heartbeatInterval", "5s").config("spark.network.timeout", "45s")
            .config("spark.network.timeoutInterval", "5s")
            .config("spark.executor.cores", "1").config("spark.cores.max", "2")
            .config("spark.sql.shuffle.partitions", "4").getOrCreate())


def mapear(particion, pausa):
    if pausa:
        time.sleep(pausa)
    for fila in csv.reader(particion):
        if fila[0].lstrip("\ufeff") == "_id":
            continue
        _, fecha, _, _, etiqueta, valor = fila
        if not INICIO <= fecha <= FIN or valor in ("NaN", ""):
            continue
        dia = date.fromisoformat(fecha)
        domingo = dia + timedelta(days=6 - dia.weekday())
        linea = int(re.search(r"\d+", etiqueta).group())
        yield (domingo.isoformat(), linea), (Decimal(valor), 1)


def reducir(a, b):
    return a[0] + b[0], a[1] + b[1]


def mapreduce(s, pausa=0, particiones=12):
    sc = s.sparkContext
    # Los workers de Compose montan la misma ruta de solo lectura.
    with TemporaryDirectory() as tmp:
        paquete = Path(tmp) / "metrobus_aula.zip"
        with ZipFile(paquete, "w") as z:
            for modulo in ["__init__.py", "datos.py", "spark_job.py"]:
                z.write(RAIZ/"src"/modulo, "src/"+modulo)
        sc.addPyFile(str(paquete))
        crudo = sc.textFile(MOVILIDAD.as_uri(), minPartitions=particiones)
        combinados = (crudo.mapPartitions(lambda filas: mapear(filas, pausa)).reduceByKey(reducir)
                      .filter(lambda par: par[1][1] == 7).collect())
    por_semana = {}
    for (domingo, linea), (total, _) in combinados:
        por_semana.setdefault(domingo, {})[linea] = total
    return {(d, l): valor for d, lineas in por_semana.items() if len(lineas) == 7
            for l, valor in lineas.items()}


def pandas_referencia():
    lineas, _, semanal = panel(*cargar())
    wide = lineas.resample("W-SUN").sum(min_count=7).loc[semanal.index]
    return {(d.date().isoformat(), int(l)): Decimal(str(v)) for (d,l),v in wide.stack().items()}


def spark_sql(s, carpeta):
    s.read.parquet(str(Path(carpeta).resolve() / "movilidad.parquet")).createOrReplaceTempView("movilidad")
    s.read.parquet(str(Path(carpeta).resolve() / "salud.parquet")).createOrReplaceTempView("salud")
    return s.sql(f"""
       WITH dias AS (
         SELECT fecha, SUM(afluencia) viajes FROM movilidad
         WHERE fecha BETWEEN DATE '{INICIO}' AND DATE '{FIN}' GROUP BY fecha
         HAVING COUNT(afluencia)=7 AND COUNT(DISTINCT linea_id)=7)
       SELECT date_add(CAST(date_trunc('week', fecha) AS DATE), 6) domingo,
              sum(viajes) viajes, sum(casos) casos
       FROM dias JOIN salud USING (fecha) GROUP BY domingo HAVING count(*)=7 ORDER BY domingo
    """)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--master", default="local[2]")
    p.add_argument("--salida", type=Path, default=RAIZ/"build/resultados/mapreduce.json")
    a = p.parse_args()
    s = sesion(a.master)
    try:
        obtenido = mapreduce(s)
        if obtenido != pandas_referencia():
            raise ValueError("MapReduce y pandas difieren por línea/semana")
        guardar_json(a.salida, {"master": a.master, "grupos": len(obtenido), "viajes": int(sum(obtenido.values()))})
        with a.salida.with_suffix(".csv").open("w", encoding="utf-8", newline="") as archivo:
            writer = csv.writer(archivo)
            writer.writerow(["domingo", "linea_id", "viajes"])
            for (domingo, linea), viajes in sorted(obtenido.items()):
                writer.writerow([domingo, linea, viajes])
    finally:
        s.stop()
