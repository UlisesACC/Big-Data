"""Repite las etapas acumuladas en un checkout temporal de HEAD y registra sus salidas."""
import argparse
from datetime import datetime, timezone
import io
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
from src.datos import RAIZ, guardar_json


def verificar(fase, salida, cluster, corpus, llm):
    salida = salida.resolve()
    salida.mkdir(parents=True, exist_ok=True)
    commit = subprocess.check_output(["git","rev-parse","HEAD"],cwd=RAIZ,text=True).strip()
    arbol = subprocess.check_output(["git","rev-parse",commit+"^{tree}"],cwd=RAIZ,text=True).strip()
    reporte = {"arbol_git":arbol, "fase":fase, "commit_local":commit, "inicio_utc":datetime.now(timezone.utc).isoformat(),
               "cluster":cluster,"completa":False,"pasos":[]}
    env = {**os.environ,"PYTHONHASHSEED":"42","OPENBLAS_NUM_THREADS":"1","OMP_NUM_THREADS":"1",
           "SPARK_LOCAL_IP":"127.0.0.1"}
    with tempfile.TemporaryDirectory(prefix="metro-aula-") as tmp:
        raiz = Path(tmp)
        archivo = subprocess.check_output(["git","archive","--format=tar",commit],cwd=RAIZ)
        with tarfile.open(fileobj=io.BytesIO(archivo)) as t:
            t.extractall(raiz, filter="data")
        def ejecutar(nombre, *args):
            inicio = time.monotonic()
            log = salida / (nombre+".log")
            with log.open("w") as out:
                proceso = subprocess.run([sys.executable,*args],cwd=raiz,env=env,stdout=out,stderr=subprocess.STDOUT)
            paso = {"paso":nombre,"retorno":proceso.returncode,"segundos":round(time.monotonic()-inicio,3)}
            reporte["pasos"].append(paso)
            guardar_json(salida/"verificacion.json",reporte)
            print(f"Fase {fase} · {nombre} · retorno {proceso.returncode}", flush=True)
            if proceso.returncode:
                for detalle in (raiz / "build").rglob("*.log"):
                    destino = salida / "diagnostico" / detalle.relative_to(raiz / "build")
                    destino.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(detalle, destino)
                raise RuntimeError(f"Falló {nombre}. Evidencia en {salida}.\n" + log.read_text(errors="replace")[-2200:])
        pruebas = ["tests/test_datos.py"]
        if fase >= 2: pruebas.append("tests/test_etl.py")
        if fase >= 4: pruebas.append("tests/test_modelos.py")
        if fase >= 5: pruebas.append("tests/test_tablero.py")
        ejecutar("pytest","-m","pytest","-q",*pruebas)
        ejecutar("notebooks","-m","src.cuadernos","01_eda_historico.ipynb","metrobus_covid.ipynb")
        ejecutar("calidad","-m","src.datos")
        ejecutar("perfil","-m","src.perfil")
        if fase >= 2:
            ejecutar("etl","-m","src.etl")
            ejecutar("benchmark","-m","src.benchmark")
        if fase >= 3:
            ejecutar("mapreduce","-m","src.spark_job")
            ejecutar("motor_unificado","-m","src.cuadernos","practicas/09_motor_unificado/09_spark_sql.ipynb")
            ejecutar("fallo_worker","-m","src.cluster",cluster)
        if fase >= 4:
            ejecutar("modelos","-m","src.modelos")
            ejecutar("diagnostico","-m","src.diagnostico")
            ejecutar("sentimiento","-m","src.sentimiento",*(["--zip",str(corpus.resolve())] if corpus else []))
            if llm:
                ejecutar("resumen_experimental","-m","src.resumen_llm","--endpoint",llm)
        if fase >= 5:
            ejecutar("kpis","-m","src.kpis")
        if fase >= 6:
            ejecutar("entrega","-m","pytest","-q","tests/test_entrega.py")
        # Conservar evidencia ligera. Los datos sintéticos se eliminan con el checkout.
        for ruta in sorted((raiz / "build/resultados").rglob("*")):
            if ruta.is_file() and ruta.suffix in {".json",".csv"}:
                dest = salida/"resultados"/ruta.relative_to(raiz/"build/resultados")
                dest.parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(ruta,dest)
    reporte["completa"] = True
    guardar_json(salida/"verificacion.json",reporte)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--fase", type=int, choices=range(1,7),required=True)
    p.add_argument("--salida",type=Path)
    p.add_argument("--cluster", choices=["local","compose"],default="local")
    p.add_argument("--zip-uci",type=Path)
    p.add_argument("--llm",help="Endpoint local de chat completions compatible con llama.cpp")
    a=p.parse_args()
    verificar(a.fase, a.salida or RAIZ/f"build/verificacion/fase_{a.fase}", a.cluster,a.zip_uci,a.llm)
