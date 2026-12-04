"""Correlaciones semanales y errores fuera de muestra por línea."""
from pathlib import Path
import argparse
import json
import numpy as np
import pandas as pd
from src.datos import RAIZ, cargar, panel


def diagnosticar(modelos, salida):
    salida.mkdir(parents=True, exist_ok=True)
    lineas, _, semanal = panel(*cargar())
    por_linea = lineas.resample("W-SUN").sum(min_count=7).loc[semanal.index].add_prefix("L")
    tabla = semanal.join(por_linea)
    for metodo in ["pearson", "spearman"]:
        tabla.corr(method=metodo).to_csv(salida / f"matriz_{metodo}.csv", index_label="serie")
    regla = json.loads((modelos / "regla.json").read_text())
    df = pd.read_csv(modelos / "pred_h3.csv").query("bloque == 'prueba'").copy()
    df["error"] = df[regla["modelo_elegido_en_validacion"]] - df.real
    df["abs_error"] = np.abs(df.error)
    for nivel in ["linea_id", "dia"]:
        g = df.groupby(nivel)
        errores = g.agg(n=("real", "size"), viajes=("real", "sum"), mae=("abs_error", "mean"),
                        sesgo=("error", "mean"), error_acumulado=("abs_error", "sum"))
        errores["wape"] = errores.error_acumulado / errores.viajes
        errores.to_csv(salida / f"error_{nivel}.csv")
    df.nlargest(5, "abs_error")[["fecha", "linea_id", "real", regla["modelo_elegido_en_validacion"],
                                "error"]].to_csv(salida / "mayores_errores.csv", index=False)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--modelos", type=Path, default=RAIZ/"build/resultados/modelos")
    p.add_argument("--salida", type=Path, default=RAIZ/"build/resultados/diagnostico")
    a = p.parse_args()
    diagnosticar(a.modelos, a.salida)
