"""Ensayo de pérdida de un worker mientras ambos tienen tareas activas."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
from urllib.request import build_opener, ProxyHandler

import psutil
import pyspark
from src.datos import RAIZ, guardar_json
from src.spark_job import sesion, mapreduce, pandas_referencia

LOCAL = "spark://127.0.0.1:17077"
COMPOSE = ["docker", "compose", "-p", "metrobus-aula", "-f", str(RAIZ/"docker/compose.yaml")]


def esperar(funcion, segundos=110):
    fin = time.monotonic() + segundos
    while time.monotonic() < fin:
        try:
            valor = funcion()
            if valor:
                return valor
        except (ConnectionError, OSError):
            pass
        time.sleep(0.35)
    raise TimeoutError("No se alcanzó la condición dentro del tiempo disponible")


def leer_json(url):
    with build_opener(ProxyHandler({})).open(url, timeout=2) as r:
        return json.load(r)


def driver(master, salida):
    s = sesion(master, "Pérdida de worker durante reduceByKey")
    try:
        ref = pandas_referencia()
        sc = s.sparkContext
        api = f"{sc.uiWebUrl}/api/v1/applications/{sc.applicationId}/executors"
        def ejecutores():
            return [x for x in leer_json(api) if x["id"] != "driver" and x["isActive"]]
        with ThreadPoolExecutor(max_workers=1) as pool:
            futuro = pool.submit(mapreduce, s, 1.2, 32)
            def trabajando():
                if futuro.done():
                    futuro.result()
                    raise RuntimeError("Terminó el job antes de observar tareas en los dos workers")
                activos = [x["id"] for x in ejecutores() if x["activeTasks"] > 0]
                return activos if len(activos) == 2 else None
            antes = esperar(trabajando)
            (salida / "en_ejecucion").touch()
            resultado = futuro.result(timeout=240)
        def superviviente():
            activos = [x["id"] for x in ejecutores()]
            return activos if len(activos) == 1 else None
        despues = esperar(superviviente)
        if resultado != ref:
            raise ValueError("Resultado incompleto tras la pérdida del worker")
        guardar_json(salida/"cluster.json", {"master": master, "activos_con_tarea_antes": antes,
            "activos_despues": despues, "job_finalizado": True, "grupos_iguales_a_pandas": len(ref),
            "total_viajes": int(sum(resultado.values()))})
    finally:
        s.stop()


def detener(proceso):
    if proceso.poll() is not None:
        return
    familia = [psutil.Process(proceso.pid), *psutil.Process(proceso.pid).children(recursive=True)]
    for p in reversed(familia):
        try: p.terminate()
        except psutil.NoSuchProcess: pass
    _, quedan = psutil.wait_procs(familia, timeout=3)
    for p in quedan:
        try: p.kill()
        except psutil.NoSuchProcess: pass


def retirar_worker(worker):
    # En POSIX, la JVM y sus ejecutores tienen un grupo exclusivo de este ensayo.
    # Detenerlos juntos impide que el worker relance un ejecutor durante su retirada.
    if os.name == "posix":
        os.killpg(worker.pid, signal.SIGKILL)
        worker.wait(timeout=10)
    else:
        detener(worker)


def ensayo(modo):
    salida = RAIZ/"build/resultados"
    salida.mkdir(parents=True, exist_ok=True)
    marca = salida/"en_ejecucion"
    marca.unlink(missing_ok=True)
    with TemporaryDirectory() as tmp, (salida/"cluster.log").open("w") as log:
        procesos = []
        env = dict(os.environ, SPARK_LOCAL_IP="127.0.0.1", SPARK_DAEMON_MEMORY="512m",
                   SPARK_MASTER_OPTS="-Dspark.worker.timeout=15")
        def lanzar(cmd):
            proc = subprocess.Popen(cmd, stdout=log, stderr=log, env=env, start_new_session=os.name=="posix")
            procesos.append(proc)
            return proc
        try:
            if modo == "compose":
                subprocess.run([*COMPOSE, "up","-d","--build","--wait"], check=True)
                trabajo = lanzar([*COMPOSE,"exec","-T","master","python","-m","src.cluster","driver",
                                  "--master","spark://master:7077"])
            else:
                clase = str(Path(pyspark.__file__).parent/"bin/spark-class")
                lanzar([clase,"org.apache.spark.deploy.master.Master","--host","127.0.0.1",
                        "--port","17077","--webui-port","17080"])
                esperar(lambda: leer_json("http://127.0.0.1:17080/json/"))
                for i in range(2):
                    worker = lanzar([clase,"org.apache.spark.deploy.worker.Worker","--host","127.0.0.1",
                                  "--webui-port",str(17081+i),"--port",str(17181+i),"--cores","1",
                                  "--memory","1g","--work-dir",str(Path(tmp)/str(i)),LOCAL])
                esperar(lambda: leer_json("http://127.0.0.1:17080/json/").get("aliveworkers")==2)
                trabajo = lanzar([sys.executable,"-m","src.cluster","driver","--master",LOCAL])
            def listo():
                if trabajo.poll() is not None:
                    raise RuntimeError("El driver terminó antes de la señal; consulte build/resultados/cluster.log")
                return marca.exists()
            esperar(listo, 160)
            if modo == "compose":
                subprocess.run([*COMPOSE,"stop","worker-b"], check=True)
            else:
                retirar_worker(worker)
            if trabajo.wait(timeout=300):
                raise RuntimeError("Falló el driver. Consulte build/resultados/cluster.log")
        finally:
            for proc in reversed(procesos): detener(proc)
            if modo == "compose" and shutil.which("docker"):
                subprocess.run([*COMPOSE,"down"], check=False)
            marca.unlink(missing_ok=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("modo", choices=["local","compose","driver"])
    p.add_argument("--master", default=LOCAL)
    a = p.parse_args()
    if a.modo=="driver":
        driver(a.master, RAIZ/"build/resultados")
    else:
        ensayo(a.modo)
