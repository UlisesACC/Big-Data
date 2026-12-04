import pandas as pd
import pytest
from src.datos import cargar, panel, calidad


@pytest.fixture(scope="module")
def fuentes():
    return cargar()


def test_contrato_historico(fuentes):
    m, h = fuentes
    q = calidad(m, h)
    assert (q["filas_movilidad"], q["filas_salud"]) == (54376, 708)
    assert q["duplicados"] == 0 and h.fecha.is_unique
    assert q["nulos"] == 17227 and q["nulos_desde_primer_dato"] == 0
    assert q["fracciones"] == 57
    assert m.loc[m.fecha.eq("2005-07-26") & m.linea_id.eq(1), "afluencia"].item() == 3032667
    assert m.loc[m.fecha.eq("2025-01-01") & m.linea_id.eq(4), "afluencia_original"].item() == "32045.00407"


def test_panel_y_semana_parcial(fuentes):
    _, dias, s = panel(*fuentes)
    assert len(dias.dropna()) == 670 and len(s) == 95
    assert (s.viajes.sum(), s.casos.sum()) == (473139585, 1145931)
    assert s.index[0] == pd.Timestamp("2020-03-08") and s.index[-1] == pd.Timestamp("2021-12-26")


def test_no_sumar_semana_con_una_linea_ausente(fuentes):
    m, h = fuentes
    m = m.drop(m.index[m.fecha.eq("2020-03-02") & m.linea_id.eq(1)])
    _, _, s = panel(m, h)
    assert len(s) == 94 and pd.Timestamp("2020-03-08") not in s.index
