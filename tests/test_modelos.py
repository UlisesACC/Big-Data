import json
import numpy as np
import pandas as pd
from src.modelos import ejecutar, datos_demanda
from src.datos import cargar, panel


def test_fechas_rezagos_y_referencias(tmp_path):
    lineas, _, _ = panel(*cargar())
    d = datos_demanda(lineas)
    fila = d[(d.fecha=="2021-07-12") & (d.linea_id==1)].iloc[0]
    assert fila.r7 == lineas.at[pd.Timestamp("2021-07-05"),1]
    ejecutar(tmp_path)
    h3 = pd.read_csv(tmp_path/"h3.csv").query("bloque=='prueba'").set_index("modelo")
    assert h3.loc["r7","n"] == 1176
    np.testing.assert_allclose(h3.loc["r7","mae"],9639.630952380952)
    h2 = pd.read_csv(tmp_path/"h2.csv").query("bloque=='prueba'").set_index("modelo")
    assert h2.loc["direccion",["tp","fp","fn","tn"]].tolist()==[4,3,3,14]
    pred = pd.read_csv(tmp_path/"pred_bayes.csv")
    assert (pred.pred_inf < pred.media).all() and (pred.media < pred.pred_sup).all()
    reg = pd.read_csv(tmp_path/"refuerzos.csv")
    assert reg.groupby("fecha").revisar_refuerzo.sum().max() <= 1
    assert (reg.loc[reg.revisar_refuerzo,"exceso"]>0).all()
    dev = pd.read_csv(tmp_path/"h3.csv").query("bloque!='prueba'")
    assert json.loads((tmp_path/"regla.json").read_text())["modelo_elegido_en_validacion"] == dev.groupby("modelo").mae.mean().idxmin()
