"""Distribuciones auditables para docencia. El perfil conserva la granularidad original."""
from pathlib import Path
import argparse
import pandas as pd
from src.datos import cargar, calidad, panel, guardar_json, RAIZ


def perfil(destino):
    m, h = cargar()
    lineas, dias, semanas = panel(m, h)
    destino = Path(destino)
    destino.mkdir(parents=True, exist_ok=True)
    fracciones = m.afluencia.notna() & m.afluencia.mod(1).ne(0)
    resumen = calidad(m, h)
    resumen.update({
        "min_salud": str(h.fecha.min().date()), "max_salud": str(h.fecha.max().date()),
        "ceros_salud": int(h.casos.eq(0).sum()),
        "ceros_movilidad": int(m.afluencia.eq(0).sum()),
        "id_sin_repetir": bool(m._id.is_unique),
        "max_dias_entre_fechas_movilidad": int(m.fecha.drop_duplicates().sort_values().diff().dt.days.max()),
        "max_dias_entre_fechas_salud": int(h.fecha.sort_values().diff().dt.days.max()),
        "lineas_dia_min_max": [int(f(m.groupby("fecha").size())) for f in (min, max)],
        "filas_movilidad_periodo": int(m.fecha.between(lineas.index.min(), lineas.index.max()).sum()),
        "dias_en_semanas_completas": int(len(semanas)*7),
        "dias_finales_excluidos": int((dias.index > semanas.index.max()).sum()),
        "nulos_pct": 100 * m.afluencia.isna().mean(),
        "semanas_por_anio": {str(a): {"semanas": len(g), "pearson": g.viajes.corr(g.casos)}
                              for a, g in semanas.groupby(semanas.index.year)},
    })
    guardar_json(destino / "perfil.json", resumen)
    por_linea = []
    for linea, g in m.sort_values("fecha").groupby("linea_id"):
        validos = g.dropna(subset=["afluencia"])
        por_linea.append({
            "linea": linea, "filas": len(g), "validas": len(validos), "nulas": int(g.afluencia.isna().sum()),
            "fracciones": int(fracciones.loc[g.index].sum()), "primer_dato": validos.fecha.min().date(),
            "minimo": validos.afluencia.min(), "mediana": validos.afluencia.median(),
            "p95": validos.afluencia.quantile(.95), "maximo": validos.afluencia.max(),
            "viajes_95_semanas": lineas.loc[:semanas.index.max(), linea].sum()
        })
    pd.DataFrame(por_linea).to_csv(destino / "perfil_lineas.csv", index=False)
    estad = pd.DataFrame({
        "viajes_red_semana": semanas.viajes.describe(percentiles=[.25, .5, .75, .95]),
        "casos_semana": semanas.casos.describe(percentiles=[.25, .5, .75, .95])
    })
    estad.to_csv(destino / "distribucion_semanal.csv", index_label="estadistico")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--salida", type=Path, default=RAIZ/"build/resultados/perfil")
    perfil(p.parse_args().salida)
