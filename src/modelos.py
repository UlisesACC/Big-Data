"""Pronósticos retrospectivos. Cada bloque se ajusta exclusivamente con fechas anteriores."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import t as student
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import Ridge
from sklearn.metrics import (average_precision_score, confusion_matrix, f1_score, precision_score, recall_score)
from sklearn.naive_bayes import GaussianNB
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.datos import RAIZ, SEMILLA, MOVILIDAD, SALUD, checksum, cargar, panel, guardar_json

BLOQUES = [("V1","2021-01-31","2021-03-21"), ("V2","2021-03-28","2021-05-16"),
           ("V3","2021-05-23","2021-07-11"), ("prueba","2021-07-18","2021-12-26")]


def bayes(ajuste, evaluacion):
    """Prior normal–inversa gamma, derivación y unidades en la práctica 05."""
    cols = ["historial", "millones"]
    centro = ajuste[cols].mean().to_numpy()
    escala = ajuste[cols].std(ddof=0).to_numpy()
    y0, sy = ajuste.casos.mean(), ajuste.casos.std(ddof=0)
    def diseno(df):
        return np.column_stack([np.ones(len(df)), (df[cols].to_numpy()-centro)/escala])
    x, z, xt = diseno(ajuste), (ajuste.casos.to_numpy()-y0)/sy, diseno(evaluacion)
    V = np.linalg.inv(np.diag([1/25, 1/4, 1/4]) + x.T @ x)
    m = V @ x.T @ z
    a = 2 + len(ajuste)/2
    b = 1 + 0.5 * (z @ z - m @ np.linalg.solve(V, m))
    radio = student.ppf(.975, 2*a)
    matriz = np.diag([sy, *(sy/escala)])
    matriz[0,1:] = -sy * centro/escala
    coef = matriz @ m + [y0, 0, 0]
    ancho = radio * np.sqrt(np.diag(matriz @ V @ matriz.T) * b/a)
    post = pd.DataFrame({"parametro":["intercepto","casos_previos","viajes_millones"], "media":coef,
                         "creible_inf":coef-ancho, "creible_sup":coef+ancho})
    media = y0 + sy*(xt @ m)
    predictivo = radio*sy*np.sqrt(b/a*(1+np.einsum("ij,jk,ik->i",xt,V,xt)))
    return post, media, media-predictivo, media+predictivo


def error_continuo(real, estimado):
    err = np.asarray(estimado)-np.asarray(real)
    return {"mae":float(np.abs(err).mean()), "rmse":float(np.sqrt(np.mean(err**2))),
            "sesgo":float(err.mean())}


def datos_demanda(lineas):
    long = lineas.rename_axis("fecha").stack().rename("real").reset_index()
    long["dia"] = long.fecha.dt.dayofweek
    long["linea_dia"] = long.linea_id.astype(str) + "_" + long.dia.astype(str)
    # Volver al calendario diario para mantener huecos al construir cada rezago.
    for k in [1, 7]:
        lag = lineas.shift(k).rename_axis("fecha").stack().rename(f"r{k}").reset_index()
        long = long.merge(lag, on=["fecha", "linea_id"], how="left", validate="one_to_one")
    media = lineas.shift(1).rolling(7, min_periods=7).mean().rename_axis("fecha").stack().rename("media7")
    return long.merge(media.reset_index(), on=["fecha","linea_id"], how="left", validate="one_to_one").dropna()


def modelo_demanda():
    trans = ColumnTransformer([("calendario",OneHotEncoder(handle_unknown="ignore"),["linea_dia"]),
                               ("escalas",StandardScaler(),["r1","r7","media7"])])
    return make_pipeline(trans, Ridge(alpha=1.0, solver="lsqr"))


def ejecutar(destino):
    destino = Path(destino)
    destino.mkdir(parents=True, exist_ok=True)
    lineas, _, semanal = panel(*cargar())
    semanal = semanal.asfreq("W-SUN")
    f = semanal.assign(historial=semanal.casos.shift(1), millones=semanal.viajes.shift(1)/1e6,
                       delta_c=semanal.casos.diff().shift(1), delta_v=semanal.viajes.diff().shift(1)/1e6)
    demanda = datos_demanda(lineas)
    h1, h2, h3, coeficientes, pred_h2, pred_h3, pred_h1 = [], [], [], [], [], [], []
    for bloque, inicio, fin in BLOQUES:
        a1 = f.loc[f.index < inicio].dropna(subset=["casos","historial","millones"])
        ev = f.loc[inicio:fin].dropna(subset=["casos","historial","millones"])
        post, pron, lo, hi = bayes(a1, ev)
        coeficientes.append(post.assign(bloque=bloque))
        pred_h1.append(pd.DataFrame(dict(fecha=ev.index,real=ev.casos,media=pron,pred_inf=lo,pred_sup=hi,bloque=bloque)))
        h1.append(dict(bloque=bloque,n_train=len(a1),n=len(ev), **error_continuo(ev.casos,pron),
                       cobertura95=float(np.mean((ev.casos>=lo)&(ev.casos<=hi))), amplitud95=float(np.mean(hi-lo))))
        # H2 necesita una semana de historia adicional para estimar los cambios anteriores.
        train, test = a1.dropna(), ev.dropna()
        feats = ["historial", "millones", "delta_c","delta_v"]
        etiquetas = (train.casos > train.historial).astype(int)
        real = (test.casos > test.historial).astype(int)
        nb = make_pipeline(StandardScaler(), GaussianNB()).fit(train[feats], etiquetas)
        prob = nb.predict_proba(test[feats])[:,1]
        for nombre, p in [("Naive Bayes",prob),("mayoria",np.full(len(test), etiquetas.mean())),
                          ("direccion",test.delta_c.gt(0).astype(float))]:
            y = np.asarray(p) >= .5
            tn, fp, fn, tp = confusion_matrix(real, y, labels=[0,1]).ravel()
            h2.append(dict(bloque=bloque,modelo=nombre,n_train=len(train),n=len(real),positivos=int(real.sum()),
                precision=precision_score(real,y,zero_division=0), sensibilidad=recall_score(real,y,zero_division=0),
                f1=f1_score(real,y,zero_division=0),ap=average_precision_score(real,p),tn=tn,fp=fp,fn=fn,tp=tp))
            pred_h2.append(pd.DataFrame(dict(fecha=test.index,real=real,probabilidad=p,alerta=y,
                                             bloque=bloque,modelo=nombre)))
        inicio_dia = pd.Timestamp(inicio)-pd.Timedelta(days=6)
        ajuste = demanda.loc[demanda.fecha < inicio_dia]
        evaluar = demanda.loc[demanda.fecha.between(inicio_dia, pd.Timestamp(fin))].copy()
        ridge = modelo_demanda().fit(ajuste,ajuste.real)
        evaluar["ridge"] = ridge.predict(evaluar).clip(0)
        for nombre in ["r1","r7","ridge"]:
            metric = error_continuo(evaluar.real, evaluar[nombre])
            h3.append(dict(bloque=bloque,modelo=nombre,n_train=len(ajuste),n=len(evaluar),**metric,
                wape=float(np.abs(evaluar[nombre]-evaluar.real).sum()/evaluar.real.sum())))
        pred_h3.append(evaluar.assign(bloque=bloque))
    h3 = pd.DataFrame(h3)
    elegido = h3.loc[h3.bloque.ne("prueba")].groupby("modelo").mae.mean().idxmin()
    # La regla se fija con la distribución del entrenamiento final. Puntuar fechas simuladas
    # posteriores solo requiere los rezagos ya observados en cada origen.
    umbral = ajuste.groupby(["linea_id","dia"]).real.quantile(.90).rename("p90_entrenamiento")
    decision = pred_h3[-1].merge(umbral, on=["linea_id","dia"], validate="many_to_one")
    decision["prediccion"] = decision[elegido]
    decision["exceso"] = (decision.prediccion-decision.p90_entrenamiento).clip(lower=0)
    decision.sort_values(["fecha","exceso","linea_id"],ascending=[True,False,True],inplace=True)
    decision["revisar_refuerzo"] = decision.exceso.gt(0) & decision.groupby("fecha").cumcount().eq(0)
    decision["modelo"] = elegido
    for nombre,tabla in {"bayes_coef":pd.concat(coeficientes),"h1_bayes":pd.DataFrame(h1),
                         "h2":pd.DataFrame(h2),"h3":h3,"pred_bayes":pd.concat(pred_h1),
                         "pred_h2":pd.concat(pred_h2),"pred_h3":pd.concat(pred_h3),
                         "refuerzos":decision[["fecha","linea_id","modelo","prediccion","p90_entrenamiento",
                                                "exceso","revisar_refuerzo","real"]]}.items():
        tabla.to_csv(destino/(nombre+".csv"),index=False)
    decision[["fecha","linea_id","prediccion","real","revisar_refuerzo"]].to_parquet(destino/"refuerzos.parquet", index=False)
    guardar_json(destino/"regla.json",{"insumos":[checksum(MOVILIDAD),checksum(SALUD)],"modelo_elegido_en_validacion":str(elegido),
        "dias_alerta":int(decision.revisar_refuerzo.sum()),"dias_prueba":int(decision.fecha.nunique()),
        "umbral_probabilidad_h2":0.5,"semilla":SEMILLA})


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--salida", type=Path, default=RAIZ/"build/resultados/modelos")
    ejecutar(p.parse_args().salida)
