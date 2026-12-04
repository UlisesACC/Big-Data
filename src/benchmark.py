"""Una consulta equivalente, tres procesos nuevos por combinación. Los datos sintéticos solo miden cómputo."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import statistics
import subprocess
import sys
import time

import psutil
from src.datos import RAIZ, guardar_json
from src.etl import snapshot


def preparar(base, escala, carpeta):
    import pyarrow.parquet as pq
    # Mismo esquema lógico y mismas mediciones. replica forma parte de la clave.
    tabla = pq.read_table(base / "movilidad.parquet", columns=["fecha", "linea_id", "afluencia"])
    for rep in range(escala):
        for fmt in ["csv", "parquet"]:
            archivo = carpeta / fmt / f"replica={rep}" / f"parte.{fmt}"
            archivo.parent.mkdir(parents=True, exist_ok=True)
            if rep:
                shutil.copyfile(carpeta / fmt / "replica=0" / archivo.name, archivo)
            elif fmt == "parquet":
                pq.write_table(tabla, archivo, compression="zstd")
            else:
                tabla.to_pandas().to_csv(archivo, index=False)


def consultar(motor, carpeta):
    # Suma en centésimas de milésima de viaje; la fuente de referencia tiene hasta cinco decimales.
    if motor == "pandas":
        import pandas as pd
        salida = []
        for archivo in sorted((carpeta / "csv").glob("replica=*/*.csv")):
            t = pd.read_csv(archivo, usecols=["linea_id", "afluencia"])
            t["unidades"] = (t.afluencia * 100000).round().astype("Int64")
            agrupado = t.groupby("linea_id").unidades.agg(["size", "count", "sum"])
            rep = int(archivo.parent.name.split("=")[1])
            salida.extend((rep, l, *fila) for l, fila in agrupado.iterrows())
    elif motor == "duckdb":
        import duckdb
        with duckdb.connect(config={"threads": 2}) as con:
            salida = con.execute("""
                SELECT replica, linea_id, count(*), count(afluencia),
                       sum(CAST(afluencia*100000 AS BIGINT)) FROM read_parquet(?, hive_partitioning=true)
                GROUP BY replica, linea_id""", [str(carpeta / "parquet/replica=*/*.parquet")]).fetchall()
    else:
        from pyspark.sql import SparkSession
        s = (SparkSession.builder.master("local[2]").appName("Benchmark semanal ESCOM")
             .config("spark.ui.enabled", "false").config("spark.sql.shuffle.partitions", "4")
             .config("spark.sql.warehouse.dir", str(carpeta / "warehouse")).getOrCreate())
        try:
            s.read.parquet(str(carpeta / "parquet")).createOrReplaceTempView("m")
            salida = s.sql("""SELECT replica, linea_id, count(*), count(afluencia),
                              sum(CAST(afluencia*100000 AS BIGINT)) FROM m GROUP BY replica,linea_id""").collect()
        finally:
            s.stop()
    filas = sorted(tuple(int(v) for v in fila) for fila in salida)
    return {"filas": sum(f[2] for f in filas), "grupos": len(filas),
            "firma": hashlib.sha256(json.dumps(filas).encode()).hexdigest()}


def medir(motor, ruta):
    inicio = time.perf_counter()
    with (ruta / "ultimo_motor.log").open("w") as log:
        p = subprocess.Popen([sys.executable, "-m", "src.benchmark", "--hijo", motor, "--base", str(ruta)],
                             stdout=subprocess.PIPE, stderr=log, text=True)
        proceso = psutil.Process(p.pid)
        pico = 0
        while p.poll() is None:
            try:
                rss = 0
                for hijo in [proceso, *proceso.children(recursive=True)]:
                    try:
                        rss += hijo.memory_info().rss
                    except psutil.NoSuchProcess:
                        pass
                pico = max(pico, rss)
            except psutil.NoSuchProcess:
                pass
            time.sleep(0.05)
        salida = p.stdout.read()
    if p.returncode:
        raise RuntimeError((ruta / "ultimo_motor.log").read_text()[-3500:])
    return time.perf_counter()-inicio, pico, json.loads(salida.strip().splitlines()[-1])


def ejecutar(base, lago, evidencia, escalas=(1, 10, 100), repeticiones=3):
    from importlib.metadata import version
    os.environ.setdefault("SPARK_LOCAL_IP", "127.0.0.1")
    base, evidencia = Path(base), Path(evidencia)
    evidencia.mkdir(parents=True, exist_ok=True)
    filas, medianas = [], []
    cpu = platform.processor() or platform.machine()
    if Path("/proc/cpuinfo").exists():
        cpu = next((l.split(":", 1)[1].strip() for l in Path("/proc/cpuinfo").read_text().splitlines()
                    if l.startswith("model name")), cpu)
    guardar_json(evidencia / "hardware.json", {"cpu": cpu, "logicos_visibles": len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else os.cpu_count(),
        "ram_sistema_bytes": psutil.virtual_memory().total, "plataforma": platform.platform(),
        "python": platform.python_version(), "versiones": {m: version(m) for m in ["pandas","duckdb","pyarrow","pyspark","psutil"]},
        "java": subprocess.run(["java","-version"], capture_output=True, text=True).stderr.splitlines()[0],
        "modo_spark": "local[2]", "muestreo_rss_s": 0.05})
    for escala in escalas:
        ruta = base / f"x{escala}"
        preparar(snapshot(lago), escala, ruta)
        firma = None
        for motor in ("pandas", "duckdb", "spark"):
            carpeta = ruta / ("csv" if motor == "pandas" else "parquet")
            bytes_disco = sum(f.stat().st_size for f in carpeta.rglob("parte.*"))
            grupo = []
            for rep in range(1, repeticiones+1):
                segundos, memoria, resultado = medir(motor, ruta)
                if firma is not None and resultado["firma"] != firma:
                    raise ValueError("Las agregaciones difieren entre motores o repeticiones")
                firma = resultado["firma"]
                fila = dict(escala=escala, sintetico=escala>1, motor=motor, repeticion=rep, segundos=segundos,
                            rss_pico_bytes=memoria, disco_bytes=bytes_disco, **resultado)
                filas.append(fila)
                grupo.append(fila)
            medianas.append(dict(escala=escala, motor=motor, filas=grupo[0]["filas"], disco_bytes=bytes_disco,
                                 segundos=statistics.median(z["segundos"] for z in grupo),
                                 rss_pico_bytes=statistics.median(z["rss_pico_bytes"] for z in grupo)))
            print(escala, motor, medianas[-1]["segundos"], flush=True)
    for nombre, datos in [("repeticiones",filas),("medianas",medianas)]:
        with (evidencia / (nombre+".csv")).open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(datos[0]))
            w.writeheader()
            w.writerows(datos)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--hijo", choices=["pandas","duckdb","spark"], help=argparse.SUPPRESS)
    p.add_argument("--base", type=Path, default=RAIZ/"build/benchmark")
    p.add_argument("--lago", type=Path, default=RAIZ/"build/lago")
    p.add_argument("--evidencia", type=Path, default=RAIZ/"build/resultados/benchmark")
    a = p.parse_args()
    if a.hijo:
        print(json.dumps(consultar(a.hijo, a.base)))
    else:
        ejecutar(a.base, a.lago, a.evidencia)
