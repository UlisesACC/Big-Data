from decimal import Decimal
import json
import duckdb
from src.etl import etl, snapshot
from src.datos import checksum


def test_reproceso_y_conservacion(tmp_path):
    carpeta = etl(lago=tmp_path)
    assert snapshot(tmp_path) == etl(lago=tmp_path) == carpeta
    meta = json.loads((carpeta / "manifiesto.json").read_text())
    assert all(checksum(carpeta / (tabla + ".parquet")) == valor["sha256"]
               for tabla, valor in meta["salidas"].items())
    with duckdb.connect() as con:
        m = con.read_parquet(str(carpeta / "movilidad.parquet"))
        assert m.filter("linea_id=4 AND fecha='2025-01-01'").project("afluencia").fetchone()[0] == Decimal("32045.00407")
        assert m.filter("linea_id=1 AND fecha='2005-07-26'").project("afluencia").fetchone()[0] == 3032667
        assert con.read_parquet(str(carpeta / "semanas.parquet")).aggregate("count(*),sum(viajes),sum(casos)").fetchone() == (95,473139585,1145931)
