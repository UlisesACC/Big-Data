"""Corte autocontenido para las dos vistas HTML."""
import json
import re
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd

from src.datos import RAIZ
from src.modelos import ejecutar


def paquete_web(entrena, prueba):
    paquete = {}
    fuentes = {}
    nombres = ("perfil perfil_lineas corte comparacion_cortes compose_final medianas hardware "
               "bayes_coef pred_bayes h1_bayes h2 h3 refuerzos mayores_errores sentimiento "
               "primer_borrador_llm resumen_llm kpis regla").split()
    for nombre in nombres:
        ruta, = RAIZ.glob(f"practicas/*/evidencia/{nombre}.*")
        fuentes[nombre] = str(ruta.relative_to(RAIZ))
        paquete[nombre] = (pd.read_csv(ruta).to_dict("records") if ruta.suffix == ".csv"
                           else json.loads(ruta.read_text()))
    paquete["fases"] = [json.loads(p.read_text()) for p in sorted((RAIZ/"docs/evidencia").glob("fase_[1-6].json"))]
    clon = json.loads((RAIZ/"docs/evidencia/clon_limpio.json").read_text())
    paquete["pruebas"] = int(re.search(r"(\d+) passed", clon["pasos"][-1]["salida"])[1])
    paquete["mapa"] = []
    for linea in (RAIZ/"docs/mapa_programa.md").read_text().splitlines():
        if linea.startswith("| ") and "../practicas/" in linea:
            tema, practica, evidencia = linea.strip("| ").split(" | ")
            paquete["mapa"].append([tema, re.findall(r"\[([^\]]+)\]\(([^)]+)\)", practica)[0],
                                    re.findall(r"\[([^\]]+)\]\(([^)]+)\)", evidencia)])
    with TemporaryDirectory() as tmp:
        ejecutar(Path(tmp))
        pred = pd.read_csv(Path(tmp)/"pred_h3.csv").query("bloque=='prueba'")
        paquete["demanda"] = pred[["fecha","linea_id","real","r1","r7","ridge","dia"]].to_dict("records")
    victorias = []
    for corte in [46,54,62,len(entrena)]:
        ajuste = entrena.iloc[:corte]
        ev = entrena.iloc[corte:corte+8] if corte < len(entrena) else prueba
        def x(tabla):
            return tabla[["casos_previos","millones_viajes_previos"]].assign(intercepto=1)
        error = abs(x(ev) @ np.linalg.lstsq(x(ajuste), ajuste.casos, rcond=None)[0] - ev.casos)
        base = abs(ev.casos_previos - ev.casos)
        victorias.append([bool(error.mean()<base.mean()),int((error<base).sum()),len(ev)])
    paquete["validacion"] = victorias
    paquete["fuentes"] = fuentes
    return paquete
