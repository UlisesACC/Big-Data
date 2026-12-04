"""Narrativa experimental de agregados con un servidor de inferencia local."""
import argparse
import json
from pathlib import Path
import re
from urllib.parse import urlparse
from urllib.request import Request, build_opener, ProxyHandler

import pandas as pd
from src.datos import RAIZ, SEMILLA, guardar_json


def resumir(endpoint, modelo, entrada, salida, libre=False):
    url = urlparse(endpoint)
    if url.scheme != "http" or url.hostname not in {"localhost","127.0.0.1","::1"}:
        raise ValueError("La práctica utiliza inferencia local en loopback.")
    datos = pd.read_csv(entrada).query("bloque == 'prueba'").set_index("modelo")
    valores = {k:f"{datos.loc[k,'wape']*100:.2f}" for k in ["r7","r1"]}
    hechos = f"Mismo día de la semana anterior: WAPE {valores['r7']} %. Día inmediato anterior: WAPE {valores['r1']} %."
    extension = "dos frases" if libre else "una frase"
    mensaje = (f"Redacta en español un resumen de {extension} para la clase de Big Data. "
               "Compara los errores de demanda del Metrobús en la prueba. Una cifra menor de WAPE "
               "significa menor error absoluto ponderado. Conserva exactamente estos porcentajes y "
               "su referencia. Usa solo estos hechos, sin sugerir causas ni intervenciones. " + hechos)
    body = {"model":modelo,"messages":[{"role":"user","content":mensaje}],"seed":SEMILLA,
            "temperature":0,"max_tokens":135,"stream":False}
    permitidos = set()
    if not libre:
        # Gramática de llama.cpp: el modelo elige redacción, el código fija datos y orden.
        etiquetas = {"r7": "el mismo día de la semana anterior", "r1": "el día inmediato anterior"}
        mejor, otro = sorted(etiquetas, key=lambda k: float(datos.loc[k, "wape"]))
        inicios = ["En la prueba, ", "Para la demanda de Metrobús, "]
        if datos.loc[mejor, "wape"] == datos.loc[otro, "wape"]:
            relaciones = [" tuvo el mismo WAPE que ", " igualó el WAPE de "]
        else:
            relaciones = [" tuvo menor WAPE que ", " obtuvo un WAPE inferior al de "]
        def referencia(k):
            return f"{etiquetas[k]} ({valores[k]} %)"
        permitidos = {i + referencia(mejor) + r + referencia(otro) + "." for i in inicios for r in relaciones}
        body["grammar"] = "root ::= " + " | ".join(json.dumps(f, ensure_ascii=False) for f in sorted(permitidos))
    request = Request(endpoint,data=json.dumps(body).encode(),headers={"Content-Type":"application/json"})
    with build_opener(ProxyHandler({})).open(request,timeout=120) as resp:
        respuesta = json.load(resp)
    texto = respuesta["choices"][0]["message"]["content"].strip()
    numeros = set(re.findall(r"\d+(?:[.,]\d+)?",texto.replace(",",".")))
    guardar_json(salida,{"estado":"EXPERIMENTAL","modelo_solicitado":modelo,
        "modelo_servidor":respuesta.get("model"),"temperature":0,"semilla":SEMILLA,
        "prompt":mensaje,"hechos":hechos,"texto_generado":texto,
        "modo":"libre" if libre else "gramatica_con_hechos",
        "coinciden_cifras_y_referencias":texto in permitidos if not libre else None,
        "coinciden_cifras":numeros==set(valores.values()),
        "uso":"Borrador docente. Revisar atribución, dirección y sentido antes de difundir."})


if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--endpoint",default="http://127.0.0.1:18989/v1/chat/completions")
    p.add_argument("--modelo",default="qwen-aula")
    p.add_argument("--entrada",type=Path,default=RAIZ/"build/resultados/modelos/h3.csv")
    p.add_argument("--salida",type=Path,default=RAIZ/"build/resultados/resumen_experimental.json")
    p.add_argument("--libre",action="store_true",help="Compara contra generación libre sin gramática")
    a=p.parse_args()
    resumir(a.endpoint,a.modelo,a.entrada,a.salida,a.libre)
