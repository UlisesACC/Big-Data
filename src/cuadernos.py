"""Ejecuta con el intérprete activo y publica un notebook solo tras completar sus celdas."""
import argparse
import os
import sys
import tempfile
from pathlib import Path

import nbformat
from nbclient import NotebookClient
from src.datos import RAIZ


def ejecutar(path):
    path = Path(path).resolve()
    nb = nbformat.read(path, as_version=4)
    # KernelManager utiliza el kernel python3 del entorno desde el cual se invoca.
    os.environ["PATH"] = str(Path(sys.executable).parent) + os.pathsep + os.environ["PATH"]
    os.environ.setdefault("MPLBACKEND", "module://matplotlib_inline.backend_inline")
    cliente = NotebookClient(nb, timeout=420, kernel_name="python3",
                             resources={"metadata": {"path": str(RAIZ)}})
    cliente.execute(cwd=str(RAIZ))
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                     suffix=".ipynb", delete=False) as archivo:
        nbformat.write(nb, archivo)
        temporal = Path(archivo.name)
    temporal.replace(path)
    print(path.name, sum(c.cell_type == "code" for c in nb.cells), "celdas ejecutadas")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("notebooks", nargs="+", type=Path)
    for ruta in parser.parse_args().notebooks:
        ejecutar(ruta)
