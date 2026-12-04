"""Contrato del corte, controles y referencia semanal común a los motores."""
from pathlib import Path
import hashlib
import json

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
MOVILIDAD = RAIZ / "afluencia_metrobus.csv"
SALUD = RAIZ / "datos/covid19_cdmx.csv"
INICIO, FIN = "2020-03-02", "2021-12-31"
SEMILLA = 42


def checksum(path):
    with Path(path).open("rb") as archivo:
        return hashlib.file_digest(archivo, "sha256").hexdigest()


def guardar_json(path, datos):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(datos, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def cargar(movilidad=MOVILIDAD, salud=SALUD):
    m = pd.read_csv(movilidad, dtype={"afluencia": str}, keep_default_na=False)
    m["afluencia_original"] = m.afluencia
    m["afluencia"] = pd.to_numeric(m.afluencia.replace({"NaN": None, "": None}), errors="raise")
    m["fecha"] = pd.to_datetime(m.fecha, format="%Y-%m-%d", errors="raise")
    m["linea_id"] = m.linea.str.extract(r"(?i)^l[ií]nea\s*([1-7])$", expand=False).astype(int)
    h = pd.read_csv(salud).rename(columns={"Fecha": "fecha", "Ciudad de México": "casos"})
    h["fecha"] = pd.to_datetime(h.fecha, format="%Y-%m-%d")
    if m.duplicated(["fecha", "linea_id"]).any() or h.fecha.duplicated().any():
        raise ValueError("Clave duplicada en el corte de origen")
    if (m.afluencia.dropna() < 0).any() or h.casos.isna().any() or (h.casos < 0).any() or h.casos.mod(1).ne(0).any():
        raise ValueError("Conteos fuera del dominio")
    return m, h


def panel(m, h):
    seleccion = m.loc[m.fecha.between(INICIO, FIN)]
    lineas = seleccion.pivot(index="fecha", columns="linea_id", values="afluencia").reindex(
        index=pd.date_range(INICIO, FIN), columns=range(1, 8))
    dias = pd.DataFrame({"viajes": lineas.sum(axis=1, min_count=7)}).join(h.set_index("fecha"))
    semanas = dias.resample("W-SUN").sum(min_count=7).dropna()
    return lineas, dias, semanas


def calidad(m, h):
    _, dias, semanas = panel(m, h)
    nulos = m.afluencia.isna()
    primera = m.fecha.where(~nulos).groupby(m.linea_id).transform("min")
    fracciones = m.afluencia.notna() & m.afluencia.mod(1).ne(0)
    return {"filas_movilidad": len(m), "bytes_movilidad": MOVILIDAD.stat().st_size,
            "filas_salud": len(h), "bytes_salud": SALUD.stat().st_size,
            "fechas_movilidad": int(m.fecha.nunique()), "lineas": int(m.linea_id.nunique()),
            "etiquetas_linea": int(m.linea.nunique()), "nulos": int(nulos.sum()),
            "nulos_desde_primer_dato": int((nulos & m.fecha.ge(primera)).sum()),
            "fracciones": int(fracciones.sum()), "duplicados": int(m.duplicated(["fecha", "linea_id"]).sum()),
            "maximo_historico": float(m.afluencia.max()), "dias_pareados": len(dias.dropna()),
            "semanas": len(semanas), "viajes": float(semanas.viajes.sum()), "casos": int(semanas.casos.sum()),
            "fecha_min": str(m.fecha.min().date()), "fecha_max": str(m.fecha.max().date())}


if __name__ == "__main__":
    guardar_json("build/calidad.json", calidad(*cargar()))
