"""Datos del mapa de calor: series semanales por estado y contornos SVG.

Lee los CSV de MexiCOVID19 (confirmados y muertes nuevos por día y estado) y el
GeoJSON de estados, y los alinea con las semanas completas (lunes a domingo) del
estudio. No necesita red: los tres archivos viven en datos/.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "datos"

# Clave INEGI -> nombre de la columna en las series de MexiCOVID19.
ESTADOS = {
    1: "Aguascalientes", 2: "Baja California", 3: "Baja California Sur", 4: "Campeche",
    5: "Coahuila", 6: "Colima", 7: "Chiapas", 8: "Chihuahua", 9: "Ciudad de México",
    10: "Durango", 11: "Guanajuato", 12: "Guerrero", 13: "Hidalgo", 14: "Jalisco",
    15: "México", 16: "Michoacán", 17: "Morelos", 18: "Nayarit", 19: "Nuevo León",
    20: "Oaxaca", 21: "Puebla", 22: "Querétaro", 23: "Quintana Roo", 24: "San Luis Potosí",
    25: "Sinaloa", 26: "Sonora", 27: "Tabasco", 28: "Tamaulipas", 29: "Tlaxcala",
    30: "Veracruz", 31: "Yucatán", 32: "Zacatecas",
}


def _albers(lon: float, lat: float) -> tuple[float, float]:
    """Cónica equivalente de Albers con paralelos 14.5° y 32.5° (la usual para México)."""
    r = math.radians
    p1, p2, p0, l0 = r(14.5), r(32.5), r(12.0), r(-102.0)
    n = (math.sin(p1) + math.sin(p2)) / 2
    c = math.cos(p1) ** 2 + 2 * n * math.sin(p1)
    rho0 = math.sqrt(c - 2 * n * math.sin(p0)) / n
    rho = math.sqrt(c - 2 * n * math.sin(r(lat))) / n
    theta = n * (r(lon) - l0)
    return rho * math.sin(theta), rho0 - rho * math.cos(theta)


def _simplificar(pts: list[tuple[float, float]], tol: float) -> list[tuple[float, float]]:
    """Douglas-Peucker iterativo."""
    if len(pts) < 4:
        return pts
    if pts[0] == pts[-1]:
        # Un anillo cerrado tiene cuerda nula: se parte por el punto más lejano.
        m = max(range(1, len(pts) - 1), key=lambda k: math.hypot(pts[k][0] - pts[0][0], pts[k][1] - pts[0][1]))
        return _simplificar(pts[: m + 1], tol)[:-1] + _simplificar(pts[m:], tol)
    mantener = [False] * len(pts)
    mantener[0] = mantener[-1] = True
    pila = [(0, len(pts) - 1)]
    while pila:
        i, j = pila.pop()
        (x1, y1), (x2, y2) = pts[i], pts[j]
        dx, dy = x2 - x1, y2 - y1
        largo = math.hypot(dx, dy) or 1e-12
        mejor, k = 0.0, None
        for m in range(i + 1, j):
            d = abs(dy * pts[m][0] - dx * pts[m][1] + x2 * y1 - y2 * x1) / largo
            if d > mejor:
                mejor, k = d, m
        if k is not None and mejor > tol:
            mantener[k] = True
            pila += [(i, k), (k, j)]
    return [p for p, ok in zip(pts, mantener) if ok]


def contornos(ancho: float = 760.0, tol: float = 0.35) -> tuple[list[dict], list[float]]:
    geo = json.loads((DATOS / "mexico_estados.geojson").read_text(encoding="utf-8"))
    por_clave = {}
    for f in geo["features"]:
        g = f["geometry"]
        polis = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        por_clave[f["properties"]["state_code"]] = [
            [[_albers(x, y) for x, y, *_ in anillo] for anillo in poli] for poli in polis
        ]
    xs = [p[0] for pol in por_clave.values() for poli in pol for a in poli for p in a]
    ys = [p[1] for pol in por_clave.values() for poli in pol for a in poli for p in a]
    esc = ancho / (max(xs) - min(xs))
    alto = (max(ys) - min(ys)) * esc
    salida = []
    for clave, nombre in ESTADOS.items():
        trazos = []
        for poli in por_clave[clave]:
            for anillo in poli:
                pts = [((x - min(xs)) * esc, (max(ys) - y) * esc) for x, y in anillo]
                pts = _simplificar(pts, tol)
                if len(pts) >= 3:
                    trazos.append("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z")
        salida.append({"clave": clave, "nombre": nombre, "d": "".join(trazos)})
    return salida, [round(ancho, 1), round(alto, 1)]


def _semanal(archivo: str, cierres: list[str]) -> list[list[int]]:
    tabla = pd.read_csv(DATOS / archivo, index_col="Fecha", parse_dates=True)
    assert set(ESTADOS.values()) <= set(tabla.columns), "Faltan estados en " + archivo
    tabla = tabla[list(ESTADOS.values())].clip(lower=0)
    # Semana lunes-domingo con cierre en el domingo, igual que el resto del estudio.
    semanal = tabla.resample("W-SUN").sum(min_count=1).reindex(pd.to_datetime(cierres)).fillna(0)
    return [[int(v) for v in semanal[nombre]] for nombre in ESTADOS.values()]


def paquete_mapa(cierres: list[str]) -> dict:
    estados, caja = contornos()
    return {
        "caja": caja, "estados": estados,
        "confirmados": _semanal("covid19_mex_confirmados.csv", cierres),
        "muertes": _semanal("covid19_mex_muertes.csv", cierres),
    }
