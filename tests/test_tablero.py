import pytest
from streamlit.testing.v1 import AppTest
from src.datos import RAIZ
from src.etl import etl
from src.kpis import indicadores
from src.modelos import ejecutar


def test_filtros_y_app(tmp_path, monkeypatch):
    lago, modelos = tmp_path/"lago",tmp_path/"modelos"
    etl(lago=lago)
    ejecutar(modelos)
    _, red=indicadores(lago,modelos)
    _, l1=indicadores(lago,modelos,linea=1)
    assert l1["viajes"]==140022429 and red["casos_cdmx"]==l1["casos_cdmx"]==1145931
    assert red["mae_h3"]==pytest.approx(9639.63095238)
    assert indicadores(lago,modelos,"2020-03-08","2020-03-08")[1]["mae_h3"] is None
    monkeypatch.setenv("METROBUS_LAGO",str(lago))
    monkeypatch.setenv("METROBUS_MODELOS",str(modelos))
    app = AppTest.from_file(str(RAIZ/"src/tablero.py"),default_timeout=20).run()
    assert not app.exception and len(app.metric)==7
    app.selectbox[0].select(1).run()
    assert not app.exception and app.metric[1].value=="140,022,429"
