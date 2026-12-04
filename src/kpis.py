"""Indicadores del corte elegido. El conteo sanitario siempre conserva el ámbito ciudad."""
import argparse
from pathlib import Path
import json
import duckdb
import numpy as np
from src.datos import RAIZ, guardar_json
from src.etl import snapshot


def indicadores(lago, modelos, desde=None, hasta=None, linea=0):
    carpeta = snapshot(lago)
    if linea not in range(8):
        raise ValueError("La cobertura es red (0) o una línea de 1 a 7")
    with duckdb.connect() as con:
        con.read_parquet(str(carpeta/"semanas.parquet")).create_view("w")
        con.read_parquet(str(carpeta/"movilidad.parquet")).create_view("m")
        minimo,maximo=con.execute("SELECT min(domingo),max(domingo) FROM w").fetchone()
        desde,hasta=desde or minimo,hasta or maximo
        df=con.execute("""
          WITH x AS (
            SELECT date_trunc('week',fecha)::DATE+6 AS domingo, sum(afluencia) AS ambito
            FROM m WHERE (?=0 OR linea_id=?) AND fecha BETWEEN CAST(? AS DATE)-6 AND ?
            GROUP BY domingo)
          SELECT w.domingo, x.ambito::DOUBLE AS viajes, w.viajes::DOUBLE AS red,w.casos
          FROM w JOIN x USING(domingo) WHERE w.domingo BETWEEN ? AND ? ORDER BY w.domingo
          """,[linea,linea,desde,hasta,desde,hasta]).df()
        if df.empty:
            raise ValueError("El intervalo no contiene ningún domingo completo")
        mae=alertas=None
        proy=Path(modelos)/"refuerzos.parquet"
        regla=Path(modelos)/"regla.json"
        manifest=json.loads((carpeta/"manifiesto.json").read_text())
        hashes=[f["sha256"] for f in manifest["fuentes"]]
        if proy.exists() and regla.exists() and json.loads(regla.read_text()).get("insumos")==hashes:
            con.read_parquet(str(proy)).create_view("r")
            mae,alertas,n=con.execute("""
              SELECT avg(abs(prediccion-real)), count(distinct CASE WHEN revisar_refuerzo THEN fecha END),count(*)
              FROM r WHERE fecha BETWEEN CAST(? AS DATE)-6 AND ? AND (?=0 OR linea_id=?)
              """,[df.domingo.min().date(),df.domingo.max().date(),linea,linea]).fetchone()
            if not n:
                mae=alertas=None
    r=df.viajes.corr(df.casos) if len(df)>=3 and df.viajes.nunique()>1 and df.casos.nunique()>1 else None
    k={"semanas":len(df),"viajes":float(df.viajes.sum()),"casos_cdmx":int(df.casos.sum()),
       "participacion_pct":float(100*df.viajes.sum()/df.red.sum()) if df.red.sum() else None,
       "pearson":float(r) if r is not None and np.isfinite(r) else None,"mae_h3":mae,"dias_refuerzo":alertas}
    return df,k


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--lago",type=Path,default=RAIZ/"build/lago")
    p.add_argument("--modelos",type=Path,default=RAIZ/"build/resultados/modelos")
    p.add_argument("--salida",type=Path,default=RAIZ/"build/resultados/kpis.json")
    a=p.parse_args()
    guardar_json(a.salida,indicadores(a.lago,a.modelos)[1])
