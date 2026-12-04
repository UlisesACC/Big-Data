"""Ejecuta celdas IPython desde la raíz en un proceso nuevo por notebook."""
import argparse
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import nbformat
from ploomber_engine import execute_notebook
from src.datos import RAIZ


def ejecutar(path):
    with TemporaryDirectory(dir=path.parent) as tmp:
        salida = Path(tmp) / path.name
        execute_notebook(path, salida, cwd=str(RAIZ), progress_bar=False)
        nb = nbformat.read(salida, 4)
        celdas = [c for c in nb.cells if c.cell_type == "code" and c.source.strip()]
        if any(c.execution_count is None or any(o.output_type == "error" for o in c.outputs) for c in celdas):
            raise RuntimeError(f"Ejecución incompleta en {path}")
        salida.replace(path)
        print(path.name, len(celdas), "celdas ejecutadas")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("notebooks", nargs="+", type=Path)
    p.add_argument("--individual", action="store_true", help=argparse.SUPPRESS)
    a = p.parse_args()
    for ruta in a.notebooks:
        if a.individual:
            ejecutar(ruta.resolve())
        else:
            subprocess.run([sys.executable, "-m", "src.cuadernos", "--individual", str(ruta.resolve())], check=True)
