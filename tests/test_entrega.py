"""Referencias académicas, navegación y regresión del estudio original."""
import json
import re

import nbformat
import numpy as np
import pytest

from src.datos import RAIZ, cargar, panel


def test_documentos_y_notebooks():
    practicas = sorted((RAIZ / "practicas").glob("[0-9][0-9]_*/README.md"))
    assert [p.parent.name[:2] for p in practicas] == [f"{numero:02d}" for numero in range(1, 11)]
    for practica in practicas:
        texto = practica.read_text(encoding="utf-8")
        assert all("## " + titulo in texto for titulo in ("Objetivo", "Método", "Resultados", "Límites"))
    for archivo in [*practicas, *sorted((RAIZ / "docs").glob("*.md")), RAIZ / "README.md",
                    RAIZ / "REPORTE_CIENCIA_DE_DATOS.md"]:
        prosa = re.sub(r"```[\s\S]*?```", "", archivo.read_text(encoding="utf-8"))
        for enlace in re.findall(r"\]\(([^)]+)\)", prosa):
            if enlace.startswith(("https://", "http://", "#", "mailto:")):
                continue
            ruta = enlace.split("#")[0]
            assert (archivo.parent / ruta).exists(), f"{archivo.name} → {ruta}"
    for nombre in ["01_eda_historico.ipynb", "metrobus_covid.ipynb",
                   "practicas/09_motor_unificado/09_spark_sql.ipynb"]:
        nb = nbformat.read(RAIZ / nombre, as_version=4)
        codigo = [c for c in nb.cells if c.cell_type == "code" and c.source.strip()]
        assert all(c.execution_count is not None and "!pip install" not in c.source for c in codigo)
        assert any(c.outputs for c in codigo)
        assert not any(o.output_type == "error" for c in codigo for o in c.outputs)


def test_html_iguales_al_panel():
    lineas, _, semanas = panel(*cargar())
    agregadas = lineas.resample("W-SUN").sum(min_count=7).loc[semanas.index]
    documentos = {}
    for archivo in ["presentacion.html", "dashboard.html"]:
        html = (RAIZ / archivo).read_text(encoding="utf-8")
        etiqueta = re.search(r'<script type="application/json" id="datos-estudio">(.*?)</script>', html, re.S)
        documentos[archivo] = json.loads(etiqueta.group(1))
        assert ('href="dashboard.html"' if archivo == "presentacion.html" else 'href="presentacion.html"') in html
    assert documentos["presentacion.html"] == documentos["dashboard.html"]
    filas = documentos["dashboard.html"]["semanas"]
    assert [f["fin"] for f in filas] == semanas.index.strftime("%Y-%m-%d").tolist()
    np.testing.assert_array_equal([f["lineas"] for f in filas], agregadas.to_numpy())
    np.testing.assert_array_equal([f["casos"] for f in filas], semanas.casos)


def test_referencia_h1_del_estudio():
    _, _, semana = panel(*cargar())
    muestra = semana.assign(casos_previos=semana.casos.shift(1), millones=semana.viajes.shift(1)/1e6).dropna()
    resultados = []
    for corte in [46, 54, 62, 70]:
        train = muestra.iloc[:corte]
        test = muestra.iloc[corte:corte+8] if corte < 70 else muestra.iloc[corte:]
        def x(tabla):
            return tabla[["casos_previos", "millones"]].assign(intercepto=1)
        estimado = x(test) @ np.linalg.lstsq(x(train), train.casos, rcond=None)[0]
        ols = (estimado - test.casos).abs()
        base = (test.casos_previos - test.casos).abs()
        resultados.append((ols.mean(), base.mean()))
    assert sum(ols_mae < base_mae for ols_mae, base_mae in resultados[:-1]) == 1
    assert len(test) == 24 and int((ols < base).sum()) == 11
    assert resultados[-1] == pytest.approx((2100.509621286819, 2194.75))


def test_contenidos_web_del_curso():
    obligatorias = {
        "presentacion": "inicio objetivo programa practicas arquitectura principios gobierno cluster ingesta almacenamiento benchmark cobertura evolucion correlaciones pronostico bayes alertas demanda analitica lenguaje indicadores-deck lectura conclusion tecnologias reproducir",
        "dashboard": "tendencias matriz dispersion datos predicciones refuerzos errores calidad-dash benchmark estado",
    }
    for nombre, ids in obligatorias.items():
        html = (RAIZ / f"{nombre}.html").read_text()
        assert all(f'id="{id_}"' in html for id_ in ids.split())
        for frase in re.finditer("redujo el MAE", html, re.I):
            assert "no concluyente" in html[max(0, frase.start()-200):frase.end()+200].lower()
    assert "Resultado no concluyente" in (RAIZ / "presentacion.html").read_text()
