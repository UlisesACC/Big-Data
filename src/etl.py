"""ETL por lotes. Cada versión es inmutable y se publica con un puntero atómico."""
import argparse
from datetime import datetime, timezone
from decimal import Decimal
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory, NamedTemporaryFile
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq
from src.datos import MOVILIDAD, SALUD, RAIZ, INICIO, FIN, cargar, checksum, guardar_json

RECURSO = "f7943c47-835d-4078-93ea-906f64b72f3b"
PORTAL = "https://datos.cdmx.gob.mx"
FICHA = PORTAL + "/dataset/afluencia-diaria-de-metrobus-cdmx"
FUENTE_SALUD = ("https://github.com/mexicovid19/Mexico-datos/blob/"
                "a31057626f6a82e79f1070c5d45267d0d5eed602/datos_abiertos/series_de_tiempo/"
                "nuevos/covid19_mex_confirmados.csv")


def leer_url(url):
    return urlopen(Request(url, headers={"User-Agent": "Estudio-academico-Metrobus/1.0"}), timeout=60)


def descargar(destino):
    def ficha(accion, identificador):
        with leer_url(f"{PORTAL}/api/3/action/{accion}?id={identificador}") as respuesta:
            doc = json.load(respuesta)
        if not doc["success"]:
            raise ValueError("El catálogo no devolvió el recurso solicitado")
        return doc["result"]
    recurso = ficha("resource_show", RECURSO)
    paquete = ficha("package_show", recurso["package_id"])
    if paquete["license_id"] not in {"CC-BY-4.0-ESP", "cc-by", "CC-BY-4.0"}:
        raise ValueError("La licencia del catálogo cambió. Revise la ficha antes de descargar.")
    url = recurso["url"]
    if urlsplit(url).scheme != "https" or urlsplit(url).hostname not in {"datos.cdmx.gob.mx", "www.datos.cdmx.gob.mx"}:
        raise ValueError("El catálogo cambió el dominio de descarga")
    destino = Path(destino)
    destino.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destino) as tmp:
        ruta = Path(tmp) / "movilidad.csv"
        with leer_url(url) as response, ruta.open("wb") as out:
            while bloque := response.read(1024 * 1024):
                out.write(bloque)
        digest = checksum(ruta)
        copia = destino / (digest + ".csv")
        if not copia.exists():
            os.replace(ruta, copia)
        guardar_json(destino / (digest + ".json"), {
            "sha256": digest, "url": url, "recurso": RECURSO, "fuente": paquete["organization"]["title"],
            "licencia": paquete["license_id"], "actualizacion_proveedor": recurso["last_modified"],
            "consulta_utc": datetime.now(timezone.utc).isoformat(), "ficha": FICHA})
    return copia


def snapshot(lago):
    lago = Path(lago)
    return lago / json.loads((lago / "actual.json").read_text())["version"]


def etl(movilidad=MOVILIDAD, salud=SALUD, lago=RAIZ / "build/lago"):
    import hashlib
    lago = Path(lago)
    lago.mkdir(parents=True, exist_ok=True)
    fuentes = [{"tabla": nombre, "archivo": Path(p).name, "sha256": checksum(p),
                "bytes": Path(p).stat().st_size, "procedencia": origen}
               for nombre, p, origen in [("movilidad", movilidad, FICHA), ("salud", salud, FUENTE_SALUD)]]
    modulos = [checksum(__file__), checksum(RAIZ / "src/datos.py")]
    codigo = hashlib.sha256("".join(modulos).encode()).hexdigest()
    version = hashlib.sha256(("".join(f["sha256"] for f in fuentes) + codigo).encode()).hexdigest()
    carpeta = lago / version
    if not carpeta.exists():
        with TemporaryDirectory(dir=lago) as provisional:
            staging = Path(provisional) / "snapshot"
            staging.mkdir()
            m, h = cargar(movilidad, salud)
            valores = [None if v in ("", "NaN") else Decimal(v) for v in m.afluencia_original]
            escala = max((max(0, -v.as_tuple().exponent) for v in valores if v is not None), default=0)
            movilidad_pa = pa.table({
                "fecha": pa.array(m.fecha.dt.date, type=pa.date32()), "linea_id": m.linea_id,
                "etiqueta_original": m.linea, "afluencia_original": m.afluencia_original,
                "afluencia": pa.array(valores, type=pa.decimal128(38, escala))})
            salud_pa = pa.table({"fecha": pa.array(h.fecha.dt.date, type=pa.date32()), "casos": h.casos})
            for nombre, tabla in [("movilidad", movilidad_pa), ("salud", salud_pa)]:
                pq.write_table(tabla, staging / f"{nombre}.parquet", compression="zstd")
            with duckdb.connect() as con:
                con.read_parquet(str(staging / "movilidad.parquet")).create_view("m")
                con.read_parquet(str(staging / "salud.parquet")).create_view("h")
                semanas = con.execute("""
                    WITH dias AS (
                      SELECT fecha, SUM(afluencia) AS viajes FROM m WHERE fecha BETWEEN ? AND ?
                      GROUP BY fecha HAVING COUNT(afluencia) = 7 AND COUNT(DISTINCT linea_id) = 7)
                    SELECT CAST(date_trunc('week', fecha) AS DATE)+6 AS domingo,
                           SUM(viajes) AS viajes, SUM(casos)::BIGINT AS casos
                    FROM dias INNER JOIN h USING(fecha) GROUP BY domingo
                    HAVING COUNT(*) = 7 ORDER BY domingo
                    """, [INICIO, FIN]).fetch_arrow_table()
            pq.write_table(semanas, staging / "semanas.parquet", compression="zstd")
            salidas = {p.stem: {"filas": pq.read_metadata(p).num_rows, "bytes": p.stat().st_size,
                                "sha256": checksum(p)} for p in sorted(staging.glob("*.parquet"))}
            guardar_json(staging / "manifiesto.json", {"version": version, "fuentes": fuentes,
                         "transformacion_sha256": codigo, "salidas": salidas})
            try:
                staging.rename(carpeta)
            except OSError:
                if not (carpeta / "manifiesto.json").is_file():
                    raise
    with NamedTemporaryFile(mode="w", dir=lago, delete=False) as puntero:
        json.dump({"version": version}, puntero)
    os.replace(puntero.name, lago / "actual.json")
    return carpeta


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--movilidad", type=Path, default=MOVILIDAD)
    p.add_argument("--salud", type=Path, default=SALUD)
    p.add_argument("--lago", type=Path, default=RAIZ / "build/lago")
    p.add_argument("--descargar", action="store_true", help="Obtiene una copia independiente del corte oficial")
    a = p.parse_args()
    fuente = descargar(a.lago.parent / "descargas") if a.descargar else a.movilidad
    print(etl(fuente, a.salud, a.lago))
