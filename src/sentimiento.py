"""Práctica auxiliar con corpus público y licencia explícita; validación por dominio."""
import argparse
from io import BytesIO
from pathlib import Path
import zipfile
from urllib.request import urlopen
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import f1_score, accuracy_score
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline
from src.datos import RAIZ, checksum, guardar_json

URL = "https://archive.ics.uci.edu/static/public/331/sentiment+labelled+sentences.zip"


def ejecutar(zip_local, salida):
    salida.mkdir(parents=True, exist_ok=True)
    if zip_local is None:
        with urlopen(URL,timeout=60) as r:
            contenido = r.read()
        zip_local = salida/"uci.zip"
        zip_local.write_bytes(contenido)
    filas = []
    with zipfile.ZipFile(BytesIO(zip_local.read_bytes())) as z:
        for nombre in sorted(z.namelist()):
            if nombre.endswith("_labelled.txt") and "__MACOSX" not in nombre:
                dominio = Path(nombre).name.split("_")[0]
                for linea in z.read(nombre).decode("utf-8").rstrip("\n").split("\n"):
                    frase, etiqueta = linea.rsplit("\t",1)
                    filas.append((dominio,frase.strip(),int(etiqueta)))
    df = pd.DataFrame(filas,columns=["dominio","texto","polaridad"])
    df["clave"] = df.texto.str.lower().str.split().str.join(" ")
    resultados = []
    for dom in sorted(df.dominio.unique()):
        test = df.loc[df.dominio==dom].drop_duplicates("clave")
        train = df.loc[(df.dominio!=dom)&~df.clave.isin(test.clave)].drop_duplicates("clave")
        m = make_pipeline(TfidfVectorizer(ngram_range=(1,2)),MultinomialNB()).fit(train.texto,train.polaridad)
        y = m.predict(test.texto)
        resultados.append({"dominio_prueba":dom,"n_train":len(train),"n_test":len(test),
                           "macro_f1":f1_score(test.polaridad,y,average="macro"),"accuracy":accuracy_score(test.polaridad,y)})
    guardar_json(salida/"sentimiento.json",{"fuente":URL,"licencia":"CC BY 4.0","sha256_zip":checksum(zip_local),
                "filas_brutas":len(df),"evaluacion":resultados})


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--zip", type=Path)
    p.add_argument("--salida", type=Path, default=RAIZ/"build/resultados/sentimiento")
    a = p.parse_args()
    ejecutar(a.zip,a.salida)
